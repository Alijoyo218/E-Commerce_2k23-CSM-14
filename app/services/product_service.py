from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.category import Category
from app.models.product import Product
from app.models.variant import Variant
from app.models.sku import SKU
from app.schemas.product import ProductCreate, ProductUpdate
from app.schemas.variant import VariantCreate
from app.schemas.sku import SKUCreate, SKUUpdate

class ProductService:
    @staticmethod
    def create_product(db: Session, data: ProductCreate) -> Product:
        # Validate slug uniqueness
        existing = db.query(Product).filter(Product.slug == data.slug).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "DuplicateSlug", "message": f"Product with slug '{data.slug}' already exists."}
            )

        # Validate canonical category exists and is active
        category = db.query(Category).filter(Category.id == data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "InvalidCategory", "message": f"Category with id {data.category_id} does not exist."}
            )

        product = Product(
            name=data.name,
            slug=data.slug,
            description=data.description,
            category_id=data.category_id,
            status=data.status,
            specifications=data.specifications or {}
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Product with id {product_id} not found."}
            )

        if data.slug is not None and data.slug != product.slug:
            existing = db.query(Product).filter(Product.slug == data.slug).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"error": "DuplicateSlug", "message": f"Product with slug '{data.slug}' already exists."}
                )
            product.slug = data.slug

        if data.category_id is not None:
            category = db.query(Category).filter(Category.id == data.category_id).first()
            if not category:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"error": "InvalidCategory", "message": f"Category with id {data.category_id} does not exist."}
                )
            product.category_id = data.category_id

        if data.name is not None:
            product.name = data.name
        if data.description is not None:
            product.description = data.description
        if data.status is not None:
            # Business rule validation: A published product must have at least one sellable SKU
            if data.status == "published":
                sellable_skus = [s for s in product.skus if s.is_active and s.stock_quantity > 0]
                if not sellable_skus:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail={
                            "error": "CannotPublishWithoutSellableSKU",
                            "message": "Product cannot be transitioned to 'published' status without at least one active sellable SKU with stock > 0."
                        }
                    )
            product.status = data.status

        if data.specifications is not None:
            product.specifications = data.specifications

        db.commit()
        db.refresh(product)
        return product

    @staticmethod
    def add_variant(db: Session, product_id: int, data: VariantCreate) -> Variant:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Product with id {product_id} not found."}
            )

        # Check if variant name already exists on this product
        existing = db.query(Variant).filter(Variant.product_id == product_id, Variant.name == data.name).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "DuplicateVariant", "message": f"Variant '{data.name}' already defined for product {product_id}."}
            )

        variant = Variant(
            product_id=product_id,
            name=data.name,
            options=data.options
        )
        db.add(variant)
        db.commit()
        db.refresh(variant)
        return variant

    @staticmethod
    def add_sku(db: Session, product_id: int, data: SKUCreate) -> SKU:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"Product with id {product_id} not found."}
            )

        # Validate SKU uniqueness across the catalog
        existing_sku = db.query(SKU).filter(SKU.sku_code == data.sku_code).first()
        if existing_sku:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={"error": "DuplicateSKU", "message": f"SKU with code '{data.sku_code}' already exists."}
            )

        # Enforce variant combination validity (CAT-04)
        defined_variants = {v.name: set(v.options) for v in product.variants}
        if defined_variants:
            # When variants are defined, the SKU must provide matching options
            for attr_name, attr_val in data.attributes.items():
                if attr_name not in defined_variants:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail={
                            "error": "InvalidVariantAttribute",
                            "message": f"Attribute '{attr_name}' is not a defined variant on product {product.id}."
                        }
                    )
                if attr_val not in defined_variants[attr_name]:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail={
                            "error": "InvalidVariantOption",
                            "message": f"Value '{attr_val}' is not a valid option for variant '{attr_name}'. Allowed: {list(defined_variants[attr_name])}."
                        }
                    )

        # Price and Stock non-negativity checks
        if data.price_cents < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "NegativePrice", "message": "SKU price cannot be negative."}
            )
        if data.stock_quantity < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": "NegativeStock", "message": "SKU stock quantity cannot be negative."}
            )

        sku = SKU(
            product_id=product_id,
            sku_code=data.sku_code,
            price_cents=data.price_cents,
            stock_quantity=data.stock_quantity,
            attributes=data.attributes or {},
            is_active=data.is_active
        )
        db.add(sku)
        db.commit()
        db.refresh(sku)
        return sku

    @staticmethod
    def update_sku(db: Session, sku_id: int, data: SKUUpdate) -> SKU:
        sku = db.query(SKU).filter(SKU.id == sku_id).first()
        if not sku:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": "NotFound", "message": f"SKU with id {sku_id} not found."}
            )

        if data.sku_code is not None and data.sku_code != sku.sku_code:
            existing = db.query(SKU).filter(SKU.sku_code == data.sku_code).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"error": "DuplicateSKU", "message": f"SKU with code '{data.sku_code}' already exists."}
                )
            sku.sku_code = data.sku_code

        if data.price_cents is not None:
            if data.price_cents < 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"error": "NegativePrice", "message": "SKU price cannot be negative."}
                )
            sku.price_cents = data.price_cents

        if data.stock_quantity is not None:
            if data.stock_quantity < 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail={"error": "NegativeStock", "message": "SKU stock quantity cannot be negative."}
                )
            sku.stock_quantity = data.stock_quantity

        if data.is_active is not None:
            sku.is_active = data.is_active

        if data.attributes is not None:
            sku.attributes = data.attributes

        db.commit()
        db.refresh(sku)
        return sku
