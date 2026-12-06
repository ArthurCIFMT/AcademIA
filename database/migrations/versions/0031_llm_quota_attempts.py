"""Tentativas e cota do provedor LLM. Revision 0031."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0031"
down_revision = "0030"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("etapa_ia", schema="academia") as table:
        table.add_column(
            sa.Column("tentativa", sa.Integer(), nullable=False, server_default="1")
        )
        table.add_column(sa.Column("provedor", sa.String(16)))
        table.add_column(sa.Column("modelo", sa.String(100)))
        table.add_column(sa.Column("quota", JSONB()))
        table.add_column(sa.Column("quota_observada_em", sa.DateTime(timezone=True)))
        table.drop_constraint("uq_etapa_execucao_tipo", type_="unique")
        table.create_unique_constraint(
            "uq_etapa_execucao_tentativa", ["execucao_id", "tipo", "tentativa"]
        )
        table.create_check_constraint("ck_etapa_tentativa", "tentativa IN (1, 2)")
        table.create_index(
            "ix_etapa_quota_provedor", ["provedor", "quota_observada_em"]
        )


def downgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM academia.etapa_ia WHERE tentativa = 2) THEN
            RAISE EXCEPTION 'A revisão anterior não suporta histórico de troca de provedor';
          END IF;
        END $$;
        """
    )
    with op.batch_alter_table("etapa_ia", schema="academia") as table:
        table.drop_index("ix_etapa_quota_provedor")
        table.drop_constraint("ck_etapa_tentativa", type_="check")
        table.drop_constraint("uq_etapa_execucao_tentativa", type_="unique")
        table.create_unique_constraint(
            "uq_etapa_execucao_tipo", ["execucao_id", "tipo"]
        )
        for name in ("quota_observada_em", "quota", "modelo", "provedor", "tentativa"):
            table.drop_column(name)
