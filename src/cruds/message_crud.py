from sqlalchemy import create_engine, insert, select, update, text

from src.config import settings
from src.database.request_classification import request_classifications_table
from src.database.user_requests import user_requests_table

from src.schemas.database import (
    UserRequestCreateSchema, 
    RequestClassificationCreateSchema,
)
from src.setup_logging import logger


class MessageCRUD:
    """Data access layer for message operations."""

    def __init__(self):
        self.user_requests_table = user_requests_table
        self.classifications_table = request_classifications_table
        self.engine = create_engine(settings.postgresql)

    def save_raw_request(self, user_request: UserRequestCreateSchema) -> int:
        logger.info(f"Saving raw request..")

        stmt = insert(self.user_requests_table).values(**user_request.model_dump()).returning(self.user_requests_table.c.id)

        with self.engine.connect() as conn:
            result = conn.execute(stmt)
            conn.commit()
            request_id = result.scalar()
        
        logger.info(f"Raw user request saved to DB with ID: {request_id}")
        return request_id

    def save_classification(self, classification: RequestClassificationCreateSchema) -> int:
        """Save classification result and return the ID."""
        logger.info(f"Saving classification..")

        stmt = insert(self.classifications_table).values(**classification.model_dump()).returning(self.classifications_table.c.id)

        with self.engine.connect() as conn:
            result = conn.execute(stmt)
            conn.commit()
            classification_id = result.scalar()
        
        logger.info(f"Classification saved to DB with ID: {classification_id}")
        return classification_id

    def update_request_status(self, request_id: int, status: str) -> None:
        """Update the status of a user request."""
        stmt = update(self.user_requests_table).where(
            self.user_requests_table.c.id == request_id
        ).values(status=status)

        with self.engine.connect() as conn:
            conn.execute(stmt)
            conn.commit()
        
        logger.info(f"Request {request_id} status updated to: {status}")
