from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StringConstraints

from app.contracts.time import UtcTimestamp

LoadKg = Annotated[
    str, StringConstraints(strict=True, pattern=r"^[0-9]{1,6}(\.[0-9]{1,2})?$")
]
Repetitions = Annotated[int, Field(strict=True, ge=1, le=10_000)]


class SessionCommand(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    schema_version: Literal[1] = 1
    solicitacao_id: UUID


class StartSession(SessionCommand):
    versao_id: UUID
    dia_ordem: Annotated[int, Field(strict=True, ge=1, le=2_147_483_647)]


class SaveSessionExercise(SessionCommand):
    revisao: Annotated[int, Field(strict=True, ge=0, lt=2_147_483_647)]
    carga_kg: LoadKg | None
    repeticoes: Repetitions | None
    feito: StrictBool


class SessionExerciseView(BaseModel):
    schema_version: Literal[1] = 1
    ordem: int
    exercicio_nome: str
    revisao: int
    carga_kg: LoadKg | None
    repeticoes: Repetitions | None
    feito: bool


class SessionSummary(BaseModel):
    id: UUID
    versao_id: UUID
    versao_numero: int
    origem: Literal["MANUAL", "IA"]
    dia_ordem: int
    dia_titulo: str
    iniciada_em: UtcTimestamp


class SessionDetail(SessionSummary):
    schema_version: Literal[1] = 1
    itens: list[SessionExerciseView]


class SessionHistory(BaseModel):
    schema_version: Literal[1] = 1
    itens: list[SessionSummary]
    pagina: int
    limite: int
    total: int
