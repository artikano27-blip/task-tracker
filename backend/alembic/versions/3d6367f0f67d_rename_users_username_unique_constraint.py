"""rename users username unique constraint

Revision ID: 3d6367f0f67d
Revises: 6b18cba14648
Create Date: 2026-11-30 15:51:06.731285

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3d6367f0f67d'
down_revision: Union[str, Sequence[str], None] = '6b18cba14648'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE users RENAME CONSTRAINT users_username_key TO uq_users_username"
    )


def downgrade() -> None:
    op.execute(
        "ALTER TABLE users RENAME CONSTRAINT uq_users_username TO users_username_key"
    )
