import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID

from src.event_store.metadata import sa_metadata


"""
Snapshots are:
	•	a cache
	•	an optimization
	•	derivable
	•	disposable

“The fully reduced state after applying all events up to step N”

So snapshots stay state-centric, not event-centric.

Snapshots are overwriteable.
Events are not.

"""


state_snapshots_table = sa.Table(
    "state_snapshots",
    sa_metadata,
    sa.Column(
        "run_id",
        UUID(as_uuid=True),
        sa.ForeignKey("runs.id"),
        primary_key=True,
        comment="Run this snapshot belongs to",
    ),
    sa.Column(
        "step",
        sa.Integer,
        nullable=False,
        comment="Last engine step included in this snapshot",
    ),
    sa.Column(
        "state",
        JSONB,
        nullable=False,
        comment="Fully reduced state at this step",
    ),
    sa.Column(
        "created_at",
        sa.DateTime,
        server_default=sa.func.now(),
        nullable=False,
        comment="Timestamp when the snapshot was recorded",
    ),
)