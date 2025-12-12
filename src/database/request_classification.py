import sqlalchemy as sa
from sqlalchemy.schema import MetaData

from src.constants import UserRequestSeverity

sa_metadata = MetaData()


request_classifications_table = sa.Table(
    "request_classifications",
    sa_metadata,
    sa.Column("id", sa.Integer, primary_key=True, autoincrement=True, comment="Primary key"),
    sa.Column("user_request_id", sa.Integer, sa.ForeignKey("user_requests.id"), nullable=False, comment="Foreign key to user_requests table"),
    sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False, comment="Timestamp when classification was created"),
    sa.Column("model", sa.VARCHAR(32), nullable=False, comment="Model version used for classification"),
    sa.Column("domain", sa.VARCHAR(16), nullable=False, comment=f"Service domain identified by the classifier: {UserRequestSeverity.list_all()}"),
    sa.Column("reasoning", sa.Text, nullable=False, comment="LLM reasoning for the classification decision"),
    sa.Column("confidence", sa.Integer, nullable=False, comment="Confidence score from 0-100"),
    sa.Column("severity", sa.VARCHAR(8), nullable=False, comment=f"Severity level: {UserRequestSeverity.list_all()}"),
)
