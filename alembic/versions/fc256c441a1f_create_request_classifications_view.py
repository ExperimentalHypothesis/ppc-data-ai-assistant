"""create_request_classifications_view

Revision ID: fc256c441a1f
Revises: 8a4861734481
Create Date: 2025-11-13 18:37:51.689874

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fc256c441a1f'
down_revision: Union[str, Sequence[str], None] = '8a4861734481'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create view for user requests with classifications."""
    op.execute("""
        CREATE VIEW request_classifications_view AS
        SELECT 
            ur.id as request_id,
            ur.created_at as request_created_at,
            ur.user_interface,
            ur.user_name,
            ur.message,
            ur.status,
            rc.id as classification_id,
            rc.created_at as classification_created_at,
            rc.model,
            rc.domain,
            rc.reasoning,
            rc.confidence,
            rc.severity
        FROM user_requests ur
        LEFT JOIN request_classifications rc ON ur.id = rc.user_request_id
        ORDER BY ur.created_at DESC, rc.created_at DESC
    """)


def downgrade() -> None:
    """Drop the view."""
    op.execute("DROP VIEW IF EXISTS request_classifications_view")
