import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.schema import MetaData

sa_metadata = MetaData()

"""
This table is sacred
	•	Append-only
	•	Ordered
	•	Never updated
	•	Never deleted

"""
state_transitions_table = sa.Table(
    "state_transitions",
    sa_metadata,
    sa.Column(
        "id",
        UUID(as_uuid=True),
        primary_key=True,
        comment="Primary key for the state transition",
    ),
    sa.Column(
        "run_id",
        UUID(as_uuid=True),
        sa.ForeignKey("runs.id"),
        nullable=False,
        index=True,
        comment="Foreign key to the runs table",
    ),
    sa.Column(
        "step",
        sa.Integer,
        nullable=False,
        comment="The sequential step number within a run",
    ),
    sa.Column(
        "agent_name",
        sa.Text,
        nullable=False,
        comment="Name of the agent that produced this transition",
    ),
    sa.Column(
        "delta",
        JSONB,
        nullable=False,
        comment="The partial state change (delta) produced by the agent",
    ),
    sa.Column(
        "created_at",
        sa.DateTime,
        server_default=sa.func.now(),
        nullable=False,
        comment="Timestamp when the transition was recorded",
    ),
    sa.UniqueConstraint("run_id", "step", name="uq_run_id_step"),
)
