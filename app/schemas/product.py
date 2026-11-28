from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.schemas.variant import VariantResponse
from app.schemas.sku import SKUResponse

class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    slug: str = Field(..., min_length=2, max_length=220)
    description: Optional[str] = None
    category_id: int = Field(..., description="Canonical category ID")
    status: str = Field("draft", description="Status: draft, published, or archived")
    specifications: Dict[str, Any] = Field(default_factory=dict, description="JSON technical specifications")

    @field_validator("slug")
    def validate_slug(cls, v: str) -> str:
        clean = v.strip().lower()
        if not all(c.isalnum() or c in "-_" for c in clean):
            raise ValueError("Slug must contain only alphanumeric characters, hyphens, or underscores.")
        return clean

    @field_validator("status")
    def validate_status(cls, v: str) -> str:
        valid_statuses = {"draft", "published", "archived"}
        clean = v.strip().lower()
        if clean not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return clean

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    slug: Optional[str] = Field(None, min_length=2, max_length=220)
    description: Optional[str] = None
    category_id: Optional[int] = None
    status: Optional[str] = None
    specifications: Optional[Dict[str, Any]] = None

    @field_validator("slug")
    def validate_slug(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        clean = v.strip().lower()
        if not all(c.isalnum() or c in "-_" for c in clean):
            raise ValueError("Slug must contain only alphanumeric characters, hyphens, or underscores.")
        return clean

    @field_validator("status")
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        valid_statuses = {"draft", "published", "archived"}
        clean = v.strip().lower()
        if clean not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return clean

class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: datetime
    variants: List[VariantResponse] = []
    skus: List[SKUResponse] = []

    model_config = ConfigDict(from_attributes=True)

class ProductListItem(BaseModel):
    id: int
    category_id: int
    name: str
    slug: str
    status: str
    sku_count: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ProductListResponse(BaseModel):
    total: int
    items: List[ProductListItem]
