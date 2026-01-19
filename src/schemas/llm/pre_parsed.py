from uuid import UUID
from pydantic import BaseModel

class PreParsedLLMOutput(BaseModel):
    """
    Important structured data extracted from user message.
    """
    product_id: UUID | None = None
    shop_id: UUID | None = None