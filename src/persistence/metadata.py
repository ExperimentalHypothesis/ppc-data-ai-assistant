from sqlalchemy.schema import MetaData

# This is the single MetaData object that all SQLAlchemy Core tables should use.
# Alembic will use this to detect changes for migrations.
sa_metadata = MetaData()

# Import all the table modules here so that Alembic can discover them.
from src.persistence.tables import runs, state_snapshots, state_transitions
