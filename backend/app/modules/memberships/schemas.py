from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.modules.billing.money import Amount

PositiveInt = Annotated[int, Field(strict=True, ge=1, le=2_147_483_647)]
LimitWindow = Literal["DIA_CIVIL"]
MembershipState = Literal["ATIVA", "ENCERRADA"]
MembershipSituation = Literal["FUTURA", "VIGENTE", "VENCIDA", "ENCERRADA"]


class MembershipInput(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class PlanFields(MembershipInput):
    nome: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    modalidade: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)
    ]
    duracao_dias: PositiveInt
    limite_acessos: PositiveInt | None = None
    preco_base: Amount | None = None
    ativo: Annotated[bool, Field(strict=True)]

    @field_validator("nome", "modalidade")
    @classmethod
    def valid_text(cls, value: str) -> str:
        if not value or "\x00" in value:
            raise ValueError("Texto inválido.")
        return value


class CreatePlan(PlanFields):
    solicitacao_id: UUID


class UpdatePlan(PlanFields):
    revisao: PositiveInt


class PlanView(PlanFields):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    revisao: int = Field(validation_alias="revision")

    @field_validator("preco_base", mode="before")
    @classmethod
    def serialized_price(cls, value: object) -> object:
        return format(value, ".2f") if isinstance(value, Decimal) else value


class MembershipStart(MembershipInput):
    solicitacao_id: UUID
    inicio: date

    @field_validator("inicio", mode="before")
    @classmethod
    def civil_date(cls, value: object) -> date:
        if type(value) is date:
            return value
        if isinstance(value, str):
            result = date.fromisoformat(value)
            if result.isoformat() == value:
                return result
        raise ValueError("Informe a data civil em AAAA-MM-DD.")


class CreateMembership(MembershipStart):
    plano_id: UUID
    plano_revisao: PositiveInt


class CorrectMembership(MembershipStart):
    plano_id: UUID | None = None
    plano_revisao: PositiveInt | None = None
    motivo: Literal["plano_incorreto", "periodo_incorreto", "erro_de_registro"]

    @model_validator(mode="after")
    def paired_plan(self) -> "CorrectMembership":
        if (self.plano_id is None) != (self.plano_revisao is None):
            raise ValueError("Informe o plano e sua revisão juntos.")
        return self


class AccessLimits(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    limite_acessos: PositiveInt | None
    janela_limite: LimitWindow | None


class MembershipView(BaseModel):
    id: UUID
    cliente_id: UUID
    plano_id: UUID
    plano_nome: str | None = None
    atendente_id: UUID
    inicio: date
    fim: date
    estado: MembershipState
    situacao: MembershipSituation
    modalidade_contratada: str
    limites_snapshot: AccessLimits


class MembershipPage[Item](BaseModel):
    itens: list[Item]
    pagina: int
    limite: int
    total: int


class MembershipHistory(MembershipPage[MembershipView]):
    ultimo_fim: date | None
