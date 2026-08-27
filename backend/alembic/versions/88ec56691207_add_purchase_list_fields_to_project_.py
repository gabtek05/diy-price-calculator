"""add purchase list fields to project_materials

Revision ID: 88ec56691207
Revises: 1e612dafa221
Create Date: 2026-08-27 14:33:54.595478

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '88ec56691207'
down_revision: Union[str, None] = '1e612dafa221'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Preserve existing data: rename rather than drop+recreate.
    op.alter_column('project_materials', 'notes', new_column_name='calculation_notes')
    op.add_column('project_materials', sa.Column('user_notes', sa.String(length=1000), nullable=True))
    # server_default so existing rows get a value under the NOT NULL
    # constraint; drop the default afterward since the ORM model always
    # supplies one explicitly and doesn't declare a server_default.
    op.add_column(
        'project_materials',
        sa.Column('is_purchased', sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.alter_column('project_materials', 'is_purchased', server_default=None)


def downgrade() -> None:
    op.drop_column('project_materials', 'is_purchased')
    op.drop_column('project_materials', 'user_notes')
    op.alter_column('project_materials', 'calculation_notes', new_column_name='notes')
