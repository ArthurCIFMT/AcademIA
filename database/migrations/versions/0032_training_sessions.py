"""Execuções de treino e revisões dos valores realizados."""

import sqlalchemy as sa
from alembic import op

revision = "0032"
down_revision = "0031"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessao_treino",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("cliente_id", sa.Uuid(), nullable=False),
        sa.Column("versao_id", sa.Uuid(), nullable=False),
        sa.Column("solicitacao_id", sa.Uuid(), nullable=False),
        sa.Column("dia_ordem", sa.Integer(), nullable=False),
        sa.Column("dia_titulo", sa.String(60), nullable=False),
        sa.Column(
            "iniciada_por",
            sa.Uuid(),
            sa.ForeignKey("academia.usuario.id"),
            nullable=False,
        ),
        sa.Column("iniciada_em", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["cliente_id", "versao_id"],
            ["academia.versao_ficha.cliente_id", "academia.versao_ficha.id"],
            name="fk_sessao_treino_versao_cliente",
        ),
        sa.UniqueConstraint(
            "cliente_id", "solicitacao_id", name="uq_sessao_treino_solicitacao"
        ),
        sa.CheckConstraint(
            "dia_ordem >= 1 AND length(btrim(dia_titulo)) > 0", "ck_sessao_treino_dia"
        ),
        schema="academia",
    )
    op.create_index(
        "ix_sessao_treino_historico",
        "sessao_treino",
        ["cliente_id", "iniciada_em", "id"],
        schema="academia",
    )
    op.create_table(
        "item_sessao_treino",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "sessao_id",
            sa.Uuid(),
            sa.ForeignKey("academia.sessao_treino.id"),
            nullable=False,
        ),
        sa.Column("ordem", sa.Integer(), nullable=False),
        sa.Column("exercicio_nome", sa.String(120), nullable=False),
        sa.UniqueConstraint("sessao_id", "ordem", name="uq_item_sessao_ordem"),
        sa.CheckConstraint(
            "ordem >= 1 AND length(btrim(exercicio_nome)) > 0",
            "ck_item_sessao_identificacao",
        ),
        schema="academia",
    )
    op.create_table(
        "revisao_item_sessao_treino",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "item_id",
            sa.Uuid(),
            sa.ForeignKey("academia.item_sessao_treino.id"),
            nullable=False,
        ),
        sa.Column("solicitacao_id", sa.Uuid(), nullable=False),
        sa.Column("revisao", sa.Integer(), nullable=False),
        sa.Column("carga_kg", sa.Numeric(8, 2)),
        sa.Column("repeticoes", sa.Integer()),
        sa.Column("feito", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("item_id", "revisao", name="uq_revisao_item_sessao_numero"),
        sa.UniqueConstraint(
            "item_id", "solicitacao_id", name="uq_revisao_item_sessao_solicitacao"
        ),
        sa.CheckConstraint(
            "revisao >= 1 AND (carga_kg IS NULL OR carga_kg BETWEEN 0 AND 999999.99) "
            "AND (repeticoes IS NULL OR repeticoes BETWEEN 1 AND 10000)",
            "ck_revisao_item_sessao_valores",
        ),
        schema="academia",
    )


def downgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM academia.sessao_treino) THEN
            RAISE EXCEPTION 'A revisão anterior não preserva as sessões de treino';
          END IF;
        END $$;
        """
    )
    for table in ("revisao_item_sessao_treino", "item_sessao_treino", "sessao_treino"):
        op.drop_table(table, schema="academia")
