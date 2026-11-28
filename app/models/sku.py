from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, CheckConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class SKU(Base):
    __tablename__ = "skus"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True
    )
    sku_code = Column(String(100), unique=True, nullable=False, index=True)
    price_cents = Column(Integer, nullable=False)  # stored in minor units (cents)
    stock_quantity = Column(Integer, default=0, nullable=False)
    attributes = Column(JSON, default=dict, nullable=False)  # materialized attribute values, e.g. {"Color": "Midnight Black"}
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        CheckConstraint("price_cents >= 0", name="check_sku_price_cents_non_negative"),
        CheckConstraint("stock_quantity >= 0", name="check_sku_stock_non_negative"),
    )

    # Relationships
    product = relationship("Product", back_populates="skus")
    assets = relationship("Asset", back_populates="sku", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SKU(id={self.id}, sku_code='{self.sku_code}', price_cents={self.price_cents}, stock={self.stock_quantity})>"
