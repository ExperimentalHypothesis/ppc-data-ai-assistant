import sqlalchemy as sa
from sqlalchemy.schema import MetaData

# This is the single MetaData object that all SQLAlchemy Core tables should use.
# Alembic will use this to detect changes for migrations.
sa_metadata = MetaData()
