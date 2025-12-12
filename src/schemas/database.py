from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

from src.constants import UserInterface, UserRequestStatus
from src.schemas.interfaces import UserMessage
from src.schemas.llm import RequestClassificationLLMSchema


class UserRequestCreateSchema(UserMessage):
    """DB schema for storing raw user requests in postgres."""
    user_interface: UserInterface = Field(description="User interface the requests come from")
    status: UserRequestStatus = Field(description="Request processing status")


class UserRequestDBSchema(UserRequestCreateSchema):
    """Schema for reading user requests from DB."""
    id: int
    created_at: datetime



class RequestClassificationCreateSchema(RequestClassificationLLMSchema):
    """DB schema for storing LLM classification results."""
    user_request_id: int = Field(description="Foreign key to user_requests table")
    model: str = Field(default="v1", description="Model version used for classification")


class RequestClassificationDBSchema(RequestClassificationCreateSchema):
    """Schema for reading classifications from DB."""
    id: int
    created_at: datetime
