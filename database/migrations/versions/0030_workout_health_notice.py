"""Aviso de dados de saúde incompletos por versão de ficha. Revision 0030."""

import sqlalchemy as sa
from alembic import op

revision = "0030"
down_revision = "0029"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "versao_ficha",
        sa.Column(
            "dados_saude_incompletos",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        schema="academia",
    )


def downgrade() -> None:
    op.drop_column("versao_ficha", "dados_saude_incompletos", schema="academia")
