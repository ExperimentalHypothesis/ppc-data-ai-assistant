"""craate 3 run tables

Revision ID: 14692a465e8c
Revises: fc256c441a1f
Create Date: 2025-12-22 16:15:28.531719

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

# Import table definitions
from src.database.tables.runs import runs_table
from src.database.tables.state_transitions import state_transitions_table
from src.database.tables.state_snapshots import state_snapshots_table


# revision identifiers, used by Alembic.
revision: str = '14692a465e8c'
down_revision: Union[str, Sequence[str], None] = 'fc256c441a1f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        runs_table.name,
        sa.Column("id", UUID(as_uuid=True), primary_key=True, comment="Primary key, UUID for the run"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False, comment="Timestamp when the run was initiated"),
        sa.Column("initial_state", JSONB, nullable=False, comment="The initial state of the engine run"),
    )

    op.create_table(
        state_transitions_table.name,
        sa.Column("id", UUID(as_uuid=True), primary_key=True, comment="Primary key for the state transition"),
        sa.Column("run_id", UUID(as_uuid=True), sa.ForeignKey("runs.id"), nullable=False, index=True, comment="Foreign key to the runs table"),
        sa.Column("step", sa.Integer, primary_key=True, comment="The sequential step number within a run, part of composite primary key"),
        sa.Column("agent_name", sa.Text, nullable=False, comment="Name of the agent that produced this transition"),
        sa.Column("delta", JSONB, nullable=False, comment="The partial state change (delta) produced by the agent"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False, comment="Timestamp when the transition was recorded"),
        sa.UniqueConstraint("run_id", "step", name="uq_run_id_step"),
    )

    op.create_table(
        state_snapshots_table.name,
        sa.Column("run_id", UUID(as_uuid=True), sa.ForeignKey("runs.id"), primary_key=True, comment="Foreign key to the runs table, part of composite primary key"),
        sa.Column("step", sa.Integer, primary_key=True, comment="The sequential step number within a run, part of composite primary key"),
        sa.Column("state", JSONB, nullable=False, comment="The full state of the engine at this step"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False, comment="Timestamp when the snapshot was recorded"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table(state_snapshots_table.name)
    op.drop_table(state_transitions_table.name)
    op.drop_table(runs_table.name)