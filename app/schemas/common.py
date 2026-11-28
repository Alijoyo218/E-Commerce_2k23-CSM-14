from typing import Optional, Any
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    error: str
    message: str
    detail: Optional[Any] = None
