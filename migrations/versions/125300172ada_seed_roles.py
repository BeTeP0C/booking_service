"""seed roles

Revision ID: 125300172ada
Revises: f17a430c7ee8
Create Date: 2026-11-29 09:39:19.045860

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import insert

revision: str = "125300172ada"
down_revision: str | Sequence[str] | None = "f17a430c7ee8"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ROLES = ("client", "broker", "admin")

roles_table = sa.table("roles", sa.column("name", sa.String))


def upgrade() -> None:
    """Upgrade schema."""
    statement = insert(roles_table)
    op.execute(
        statement.values([{"name": name} for name in ROLES]).on_conflict_do_nothing(
            index_elements=["name"]
        )
    )


def downgrade() -> None:
    op.execute(roles_table.delete().where(roles_table.c.name.in_(ROLES)))
