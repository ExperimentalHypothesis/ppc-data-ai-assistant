import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from src.persistence.metadata import sa_metadata

"""
This table is sacred
	•	Append-only
	•	Ordered
	•	Never updated
	•	Never deleted

Each row represent one immutable fact:
	•	who caused it
	•	when
	•	in what run
	•	in what order
	•	what kind of fact it is
	•	its payload
	
"""
state_transitions_table = sa.Table(
    "state_transitions",
    sa_metadata,
    sa.Column(
        "id",
        UUID(as_uuid=True),
        primary_key=True,
        comment="Primary key for the event",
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
        comment="Engine step number within a run",
    ),
    sa.Column(
        "agent_name",
        sa.Text,
        nullable=False,
        comment="Agent that emitted this event",
    ),
    sa.Column(
        "event_type",
        sa.Text,
        nullable=False,
        comment="Discriminator for the event type",
    ),
    sa.Column(
        "payload",
        JSONB,
        nullable=False,
        comment="Event payload (validated Pydantic model dump)",
    ),
    sa.Column(
        "created_at",
        sa.DateTime,
        server_default=sa.func.now(),
        nullable=False,
        comment="Timestamp when the event was recorded",
    ),
    sa.Index("ix_run_step", "run_id", "step"),
)