from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True
    )
    sku_id = Column(
        Integer,
        ForeignKey("skus.id", ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
        index=True
    )
    storage_key_or_url = Column(String(500), nullable=False)
    role = Column(String(50), default="gallery", nullable=False)  # thumbnail, hero, gallery
    alt_text = Column(String(255), nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    product = relationship("Product", back_populates="assets")
    sku = relationship("SKU", back_populates="assets")

    def __repr__(self):
        return f"<Asset(id={self.id}, product_id={self.product_id}, role='{self.role}', url='{self.storage_key_or_url}')>"
