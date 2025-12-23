import sqlalchemy as sa
from sqlalchemy.schema import MetaData

from src.constants import UserInterface, UserRequestStatus

from src.database.metadata import sa_metadata


user_requests_table = sa.Table(
    "user_requests",
    sa_metadata,
    sa.Column("id", sa.Integer, primary_key=True, autoincrement=True, comment="Primary key"),
    sa.Column("created_at", sa.DateTime, server_default=sa.func.now(), nullable=False, comment="Timestamp when request was received"),
    sa.Column("user_interface", sa.VARCHAR(32), nullable=False, comment=f"User interface the requests come from: {UserInterface.list_all()}"),
    sa.Column("user_name", sa.Text, nullable=True, comment="Name of the user who made the request"),
    sa.Column("message", sa.Text, nullable=False, comment="Original user message/request content"),
    sa.Column("status", sa.VARCHAR(16), nullable=False, comment=f"Request processing status: {UserRequestStatus.list_all()}"),
)
