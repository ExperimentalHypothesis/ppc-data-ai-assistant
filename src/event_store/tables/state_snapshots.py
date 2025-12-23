import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.schema import MetaData

sa_metadata = MetaData()


state_snapshots_table = sa.Table(
    "state_snapshots",
    sa_metadata,
    sa.Column(
        "run_id",
        UUID(as_uuid=True),
        sa.ForeignKey("runs.id"),
        primary_key=True,
        comment="Foreign key to the runs table, part of composite primary key",
    ),
    sa.Column(
        "step",
        sa.Integer,
        comment="The sequential step number within a run, part of composite primary key",
    ),
    sa.Column(
        "state",
        JSONB,
        nullable=False,
        comment="The full state of the engine at this step",
    ),
    sa.Column(
        "created_at",
        sa.DateTime,
        server_default=sa.func.now(),
        nullable=False,
        comment="Timestamp when the snapshot was recorded",
    ),
)
