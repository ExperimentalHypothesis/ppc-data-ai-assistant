"""create user_request table

Revision ID: 8a4861734481
Revises: 
Create Date: 2025-10-04 16:16:40.411758

"""
from typing import Sequence, Union

from alembic import op

from src.database.request_classification import request_classifications_table
from src.database.user_requests import user_requests_table

# revision identifiers, used by Alembic.
revision: str = '8a4861734481'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # 1. Enable necessary PostgreSQL extensions for vectors

    op.execute("CREATE EXTENSION IF NOT EXISTS vector;")

    op.create_table(user_requests_table.name, *user_requests_table.columns)
    op.create_table(request_classifications_table.name, *request_classifications_table.columns)

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table(user_requests_table.name)
    op.drop_table(request_classifications_table.name)
