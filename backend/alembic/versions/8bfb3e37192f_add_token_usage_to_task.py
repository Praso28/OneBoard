"""Add token_usage to Task

Revision ID: 8bfb3e37192f
Revises: ef8870c0bb1f
Create Date: 2026-06-25 17:18:39.478643

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '8bfb3e37192f'
down_revision: Union[str, Sequence[str], None] = 'ef8870c0bb1f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('tasks', sa.Column('token_usage', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('tasks', 'token_usage')
    # ### end Alembic commands ###
