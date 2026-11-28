from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class Variant(Base):
    __tablename__ = "variants"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True
    )
    name = Column(String(100), nullable=False)  # e.g., "Color", "Storage", "Connectivity"
    options = Column(JSON, nullable=False, default=list)  # e.g., ["Midnight Black", "Starlight Silver"]
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    product = relationship("Product", back_populates="variants")

    def __repr__(self):
        return f"<Variant(id={self.id}, product_id={self.product_id}, name='{self.name}', options={self.options})>"
