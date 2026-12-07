from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class TrainingSession(Base):
    __tablename__ = "sessao_treino"
    __table_args__ = (
        ForeignKeyConstraint(
            ["cliente_id", "versao_id"],
            ["academia.versao_ficha.cliente_id", "academia.versao_ficha.id"],
            name="fk_sessao_treino_versao_cliente",
        ),
        UniqueConstraint(
            "cliente_id", "solicitacao_id", name="uq_sessao_treino_solicitacao"
        ),
        CheckConstraint(
            "dia_ordem >= 1 AND length(btrim(dia_titulo)) > 0", "ck_sessao_treino_dia"
        ),
        Index("ix_sessao_treino_historico", "cliente_id", "iniciada_em", "id"),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    cliente_id: Mapped[UUID]
    versao_id: Mapped[UUID]
    solicitacao_id: Mapped[UUID]
    dia_ordem: Mapped[int]
    dia_titulo: Mapped[str] = mapped_column(String(60))
    iniciada_por: Mapped[UUID] = mapped_column(ForeignKey("academia.usuario.id"))
    iniciada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class SessionExercise(Base):
    __tablename__ = "item_sessao_treino"
    __table_args__ = (
        UniqueConstraint("sessao_id", "ordem", name="uq_item_sessao_ordem"),
        CheckConstraint(
            "ordem >= 1 AND length(btrim(exercicio_nome)) > 0",
            "ck_item_sessao_identificacao",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    sessao_id: Mapped[UUID] = mapped_column(ForeignKey("academia.sessao_treino.id"))
    ordem: Mapped[int]
    exercicio_nome: Mapped[str] = mapped_column(String(120))


class SessionExerciseRevision(Base):
    __tablename__ = "revisao_item_sessao_treino"
    __table_args__ = (
        UniqueConstraint("item_id", "revisao", name="uq_revisao_item_sessao_numero"),
        UniqueConstraint(
            "item_id", "solicitacao_id", name="uq_revisao_item_sessao_solicitacao"
        ),
        CheckConstraint(
            "revisao >= 1 AND (carga_kg IS NULL OR carga_kg BETWEEN 0 AND 999999.99) "
            "AND (repeticoes IS NULL OR repeticoes BETWEEN 1 AND 10000)",
            "ck_revisao_item_sessao_valores",
        ),
    )

    id: Mapped[UUID] = mapped_column(primary_key=True)
    item_id: Mapped[UUID] = mapped_column(ForeignKey("academia.item_sessao_treino.id"))
    solicitacao_id: Mapped[UUID]
    revisao: Mapped[int]
    carga_kg: Mapped[Decimal | None] = mapped_column(Numeric(8, 2))
    repeticoes: Mapped[int | None]
    feito: Mapped[bool]
