from pydantic import BaseModel, Field


class UserMessage(BaseModel):
    """Raw message request as it comes from a user."""

    user_name: str | None = Field(
        default=None, description="Name of the user who made the request"
    )
    message: str = Field(description="Original user message/request content")
