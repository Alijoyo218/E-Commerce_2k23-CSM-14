from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, ConfigDict

class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: str = Field(..., min_length=1, max_length=120)
    description: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: bool = True

    @field_validator("slug")
    def validate_slug(cls, v: str) -> str:
        clean = v.strip().lower()
        if not all(c.isalnum() or c in "-_" for c in clean):
            raise ValueError("Slug must contain only alphanumeric characters, hyphens, or underscores.")
        return clean

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    slug: Optional[str] = Field(None, min_length=1, max_length=120)
    description: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: Optional[bool] = None

    @field_validator("slug")
    def validate_slug(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        clean = v.strip().lower()
        if not all(c.isalnum() or c in "-_" for c in clean):
            raise ValueError("Slug must contain only alphanumeric characters, hyphens, or underscores.")
        return clean

class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class CategoryTreeNode(CategoryResponse):
    children: List["CategoryTreeNode"] = []

    model_config = ConfigDict(from_attributes=True)
