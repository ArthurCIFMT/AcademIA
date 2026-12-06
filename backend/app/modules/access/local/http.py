from collections.abc import Callable
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, Response
from sqlalchemy.orm import Session, sessionmaker

from app.modules.access.attendance.service import current_occupancy, lock_passages
from app.modules.access.authorization.service import AccessError
from app.modules.access.biometrics.http import BoundPhotoRoute
from app.modules.access.biometrics.images import InvalidFaceImage
from app.modules.access.biometrics.provider import FacialProvider
from app.modules.access.events.contracts import (
    AccessEventsSettings,
    CaptureRequest,
    Origin,
)
from app.modules.access.events.models import AccessEvent
from app.modules.access.events.service import (
    EventRequest,
    IdentificationConflict,
    from_capture,
    receive,
)
from app.modules.access.integrations.turnstile.contracts import AccessSettings
from app.modules.access.local.service import (
    LocalOperation,
    LocalReceipt,
    enter,
    exit_anonymously,
)
from app.modules.access.manual.contracts import ManualConfirmation
from app.modules.access.manual.service import confirm_manual_identity
from app.policies.access import Operation
from app.policies.http import AuthenticatedActor, require_permission


class LocalCapture(CaptureRequest):
    direcao: Literal["ENTRADA"] = "ENTRADA"


def local_turnstile_router(
    sessions: Callable[[], sessionmaker[Session]],
    provider: FacialProvider | None,
    identity: AccessEventsSettings | None,
    access: AccessSettings | None,
    *,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1/atendimento/catraca",
        tags=["Biometria catraca"],
        route_class=BoundPhotoRoute,
    )
    capture_origin: Origin = "ACADEMIA_CATRACA"

    def finish(response: Response, result: tuple[LocalReceipt, bool]) -> LocalReceipt:
        response.headers["Cache-Control"] = "no-store"
        receipt, created = result
        response.status_code = 201 if created else 200
        return receipt

    @router.post("/entradas", responses={201: {"model": LocalReceipt}})
    def capture(
        data: LocalCapture,
        actor: AuthenticatedActor,
        request: Request,
        response: Response,
    ) -> LocalReceipt:
        require_permission(actor, Operation.AUTHORIZE_ACCESS)
        if access is None or identity is None:
            raise HTTPException(503)
        try:
            with sessions().begin() as db:
                receipt, _ = receive(
                    db,
                    EventRequest.capture(data, actor.user_id, origin=capture_origin),
                    lambda: from_capture(
                        db, data, provider, identity.similarity_threshold
                    ),
                )
                if receipt.resultado != "IDENTIFICADO":
                    return finish(
                        response,
                        (
                            LocalReceipt(
                                resultado=receipt.resultado,
                                falha_id=receipt.id,
                                total_presentes=current_occupancy(db),
                            ),
                            False,
                        ),
                    )
                event = db.get_one(AccessEvent, receipt.id)
                result = enter(
                    db,
                    event,
                    data.evento_id,
                    settings=access,
                    now=clock(),
                    actor_id=actor.user_id,
                    correlation=request.state.correlation_id,
                )
        except InvalidFaceImage:
            raise HTTPException(422) from None
        except IdentificationConflict:
            raise HTTPException(409) from None
        except AccessError as error:
            raise HTTPException(error.status) from None
        return finish(response, result)

    @router.post(
        "/entradas/{failure_id}/manual", responses={201: {"model": LocalReceipt}}
    )
    def manual(
        failure_id: UUID,
        data: ManualConfirmation,
        actor: AuthenticatedActor,
        request: Request,
        response: Response,
    ) -> LocalReceipt:
        require_permission(actor, Operation.AUTHORIZE_ACCESS)
        if access is None:
            raise HTTPException(503)
        try:
            with sessions().begin() as db:
                lock_passages(db)
                failure = db.get(AccessEvent, failure_id)
                if failure is None or failure.origem != capture_origin:
                    raise AccessError(404)
                event_id = confirm_manual_identity(
                    db,
                    failure_id,
                    data,
                    actor_id=actor.user_id,
                    correlation_id=request.state.correlation_id,
                    max_age_seconds=access.access_identification_max_age_seconds,
                    clock=clock,
                )
                event = db.get_one(AccessEvent, event_id)
                result = enter(
                    db,
                    event,
                    event_id,
                    settings=access,
                    now=clock(),
                    actor_id=actor.user_id,
                    correlation=request.state.correlation_id,
                )
        except AccessError as error:
            raise HTTPException(error.status) from None
        return finish(response, result)

    @router.post("/saidas", responses={201: {"model": LocalReceipt}})
    def leave(
        data: LocalOperation,
        actor: AuthenticatedActor,
        request: Request,
        response: Response,
    ) -> LocalReceipt:
        require_permission(actor, Operation.AUTHORIZE_ACCESS)
        try:
            with sessions().begin() as db:
                result = exit_anonymously(
                    db,
                    data.evento_id,
                    actor_id=actor.user_id,
                    correlation=request.state.correlation_id,
                    now=clock(),
                )
        except AccessError as error:
            raise HTTPException(error.status) from None
        return finish(response, result)

    return router
