import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.schema import MetaData

sa_metadata = MetaData()


"""
Invariants
	•	Written once
	•	Never mutated
	•	Contains only facts, never interpretations
"""

runs_table = sa.Table(
    "runs",
    sa_metadata,
    sa.Column(
        "id",
        UUID(as_uuid=True),
        primary_key=True,
        comment="Primary key, UUID for the run",
    ),
    sa.Column(
        "created_at",
        sa.DateTime,
        server_default=sa.func.now(),
        nullable=False,
        comment="Timestamp when the run was initiated",
    ),
    sa.Column(
        "initial_state",
        JSONB,
        nullable=False,
        comment="The initial state of the engine run",
    ),
)
