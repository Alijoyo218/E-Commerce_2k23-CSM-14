from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.sku import SKU
from app.schemas.sku import SKUUpdate, SKUResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/admin/skus", tags=["Admin SKUs"])

@router.patch("/{id}", response_model=SKUResponse)
def update_sku(
    id: int,
    payload: SKUUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Update price, stock, or active status; authenticated administrator only.
    """
    sku = ProductService.update_sku(db, id, payload)
    return SKUResponse.from_orm_custom(sku)

@router.get("/{id}", response_model=SKUResponse)
def get_sku_by_id(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Retrieve single SKU record.
    """
    sku = db.query(SKU).filter(SKU.id == id).first()
    if not sku:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"SKU with id {id} not found."}
        )
    return SKUResponse.from_orm_custom(sku)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sku(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Delete a SKU record.
    """
    sku = db.query(SKU).filter(SKU.id == id).first()
    if not sku:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"SKU with id {id} not found."}
        )
    db.delete(sku)
    db.commit()
    return None
