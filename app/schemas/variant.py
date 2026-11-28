from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, ConfigDict

class VariantBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    options: List[str] = Field(..., min_length=1)

class VariantCreate(VariantBase):
    pass

class VariantResponse(VariantBase):
    id: int
    product_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
