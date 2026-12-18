"""concept hierarchy

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-17 21:47:56.532674
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # server_default lets the column be added to existing rows; the seed sets real values.
    op.add_column(
        "concepts",
        sa.Column("level", sa.String(length=20), nullable=False, server_default="subtopic"),
    )
    op.add_column("concepts", sa.Column("parent_id", sa.String(length=100), nullable=True))
    op.create_foreign_key(
        "concepts_parent_id_fkey",
        "concepts",
        "concepts",
        ["parent_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("concepts_parent_id_fkey", "concepts", type_="foreignkey")
    op.drop_column("concepts", "parent_id")
    op.drop_column("concepts", "level")
