from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator, ConfigDict

class SKUBase(BaseModel):
    sku_code: str = Field(..., min_length=2, max_length=100)
    price_cents: int = Field(..., ge=0, description="Price in minor units (e.g. 19999 for $199.99)")
    stock_quantity: int = Field(0, ge=0, description="Inventory stock quantity (must be >= 0)")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="Concrete variant attribute combination")
    is_active: bool = True

    @field_validator("sku_code")
    def validate_sku_code(cls, v: str) -> str:
        clean = v.strip().upper()
        if not clean:
            raise ValueError("SKU code cannot be blank")
        return clean

class SKUCreate(SKUBase):
    pass

class SKUUpdate(BaseModel):
    sku_code: Optional[str] = Field(None, min_length=2, max_length=100)
    price_cents: Optional[int] = Field(None, ge=0)
    stock_quantity: Optional[int] = Field(None, ge=0)
    attributes: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

    @field_validator("sku_code")
    def validate_sku_code(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        clean = v.strip().upper()
        if not clean:
            raise ValueError("SKU code cannot be blank")
        return clean

class SKUResponse(BaseModel):
    id: int
    product_id: int
    sku_code: str
    price_cents: int
    price_formatted: str
    stock_quantity: int
    attributes: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_orm_custom(cls, sku_obj) -> "SKUResponse":
        dollars = sku_obj.price_cents / 100.0
        return cls(
            id=sku_obj.id,
            product_id=sku_obj.product_id,
            sku_code=sku_obj.sku_code,
            price_cents=sku_obj.price_cents,
            price_formatted=f"${dollars:,.2f}",
            stock_quantity=sku_obj.stock_quantity,
            attributes=sku_obj.attributes or {},
            is_active=sku_obj.is_active,
            created_at=sku_obj.created_at,
            updated_at=sku_obj.updated_at,
        )
