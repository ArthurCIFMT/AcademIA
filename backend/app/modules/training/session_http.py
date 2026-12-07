from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path, Query, Request, Response
from sqlalchemy.orm import Session, sessionmaker

from app.modules.training.session_schemas import (
    SaveSessionExercise,
    SessionDetail,
    SessionExerciseView,
    SessionHistory,
    StartSession,
)
from app.modules.training.sessions import (
    read_session,
    save_exercise,
    session_history,
    start_session,
)
from app.modules.training.workouts import WorkoutError
from app.policies.http import AuthenticatedActor


def session_router(get_sessions: Callable[[], sessionmaker[Session]]) -> APIRouter:
    router = APIRouter(prefix="/sessoes", tags=["Sessões de treino"])

    @contextmanager
    def transaction(response: Response) -> Iterator[Session]:
        response.headers["Cache-Control"] = "no-store"
        try:
            with get_sessions().begin() as session:
                yield session
        except WorkoutError as exc:
            raise HTTPException(exc.status) from None

    @router.get("")
    def history(
        client_id: UUID,
        actor: AuthenticatedActor,
        response: Response,
        pagina: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
        limite: Annotated[int, Query(ge=1, le=100)] = 20,
    ) -> SessionHistory:
        with transaction(response) as db:
            return session_history(db, actor, client_id, pagina, limite)

    @router.post("", status_code=201)
    def start(
        client_id: UUID,
        data: StartSession,
        actor: AuthenticatedActor,
        request: Request,
        response: Response,
    ) -> SessionDetail:
        with transaction(response) as db:
            return start_session(
                db, actor, client_id, data, request.state.correlation_id
            )

    @router.get("/{session_id}")
    def read(
        client_id: UUID, session_id: UUID, actor: AuthenticatedActor, response: Response
    ) -> SessionDetail:
        with transaction(response) as db:
            return read_session(db, actor, client_id, session_id)

    @router.put("/{session_id}/itens/{position}")
    def save(
        client_id: UUID,
        session_id: UUID,
        position: Annotated[int, Path(ge=1, le=2_147_483_647)],
        data: SaveSessionExercise,
        actor: AuthenticatedActor,
        request: Request,
        response: Response,
    ) -> SessionExerciseView:
        with transaction(response) as db:
            return save_exercise(
                db,
                actor,
                client_id,
                session_id,
                position,
                data,
                request.state.correlation_id,
            )

    return router
