"""add column age in profile table

Revision ID: ac3cea344659
Revises: 77810b1a4f11
Create Date: 2025-12-23 15:12:09.066843

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ac3cea344659'
down_revision: Union[str, Sequence[str], None] = '77810b1a4f11'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Check if column exists before adding
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [col['name'] for col in inspector.get_columns('profile')]
    
    if 'age' not in columns:
        op.add_column('profile', sa.Column('age', sa.Integer()))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('profile', 'age')
