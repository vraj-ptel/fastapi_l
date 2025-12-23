"""add column website in Profile table

Revision ID: a2b0c67d7c61
Revises: ac3cea344659
Create Date: 2025-12-23 16:02:45.641474

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a2b0c67d7c61'
down_revision: Union[str, Sequence[str], None] = 'ac3cea344659'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('profile',sa.Column('website',sa.String(250)))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('profile', 'website')
