from typing import List, Optional
from fastapi import APIRouter, Depends, status, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import require_admin
from app.models.product import Product
from app.models.variant import Variant
from app.models.sku import SKU
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse, ProductListItem, ProductListResponse
from app.schemas.variant import VariantCreate, VariantResponse
from app.schemas.sku import SKUCreate, SKUResponse
from app.services.product_service import ProductService

router = APIRouter(prefix="/admin/products", tags=["Admin Products"])

def serialize_product(product: Product) -> ProductResponse:
    skus_formatted = [SKUResponse.from_orm_custom(s) for s in product.skus]
    variants_resp = [
        VariantResponse(
            id=v.id,
            product_id=v.product_id,
            name=v.name,
            options=v.options,
            created_at=v.created_at,
            updated_at=v.updated_at
        ) for v in product.variants
    ]
    return ProductResponse(
        id=product.id,
        category_id=product.category_id,
        name=product.name,
        slug=product.slug,
        description=product.description,
        status=product.status,
        specifications=product.specifications or {},
        created_at=product.created_at,
        updated_at=product.updated_at,
        variants=variants_resp,
        skus=skus_formatted
    )

@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Create a draft product; authenticated administrator only.
    """
    product = ProductService.create_product(db, payload)
    return serialize_product(product)

@router.get("", response_model=ProductListResponse)
def get_products(
    status_filter: Optional[str] = Query(None, alias="status"),
    category_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Return administrative product records with pagination and filtering; authenticated administrator only.
    """
    query = db.query(Product)
    if status_filter:
        query = query.filter(Product.status == status_filter)
    if category_id:
        query = query.filter(Product.category_id == category_id)

    total = query.count()
    products = query.order_by(Product.id.desc()).offset((page - 1) * limit).limit(limit).all()

    items = [
        ProductListItem(
            id=p.id,
            category_id=p.category_id,
            name=p.name,
            slug=p.slug,
            status=p.status,
            sku_count=len(p.skus),
            created_at=p.created_at,
            updated_at=p.updated_at
        )
        for p in products
    ]
    return ProductListResponse(total=total, items=items)

@router.get("/{id}", response_model=ProductResponse)
def get_product_by_id(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Retrieve product details with all associated variants and materialized SKUs.
    """
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"Product with id {id} not found."}
        )
    return serialize_product(product)

@router.patch("/{id}", response_model=ProductResponse)
def update_product(
    id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Update product content or status; authenticated administrator only.
    """
    product = ProductService.update_product(db, id, payload)
    return serialize_product(product)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Delete a product and all its cascading variants, skus, and assets.
    """
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"Product with id {id} not found."}
        )
    db.delete(product)
    db.commit()
    return None

@router.post("/{id}/variants", response_model=VariantResponse, status_code=status.HTTP_201_CREATED)
def add_product_variant(
    id: int,
    payload: VariantCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Define a variant dimension (e.g. Color, Storage) and its allowed options for a product.
    """
    variant = ProductService.add_variant(db, id, payload)
    return variant

@router.get("/{id}/variants", response_model=List[VariantResponse])
def get_product_variants(
    id: int,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Retrieve all declared variant dimensions for a product.
    """
    product = db.query(Product).filter(Product.id == id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "NotFound", "message": f"Product with id {id} not found."}
        )
    return product.variants

@router.post("/{id}/skus", response_model=SKUResponse, status_code=status.HTTP_201_CREATED)
def add_sku(
    id: int,
    payload: SKUCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(require_admin)
):
    """
    Add a validated SKU; authenticated administrator only.
    Validates variant attribute combinations, unique SKU code, non-negative price and stock.
    """
    sku = ProductService.add_sku(db, id, payload)
    return SKUResponse.from_orm_custom(sku)
