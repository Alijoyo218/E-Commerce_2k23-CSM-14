import pytest
from sqlalchemy.exc import IntegrityError
from app.models.category import Category
from app.models.product import Product
from app.models.sku import SKU

def test_db_enforces_category_slug_uniqueness(db_session):
    c1 = Category(name="Electronics", slug="electronics")
    db_session.add(c1)
    db_session.commit()

    # Direct database insertion with duplicate slug
    c2 = Category(name="Electronics Duplicate", slug="electronics")
    db_session.add(c2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_db_enforces_product_slug_uniqueness(db_session):
    c = Category(name="Laptops", slug="laptops")
    db_session.add(c)
    db_session.commit()

    p1 = Product(name="Zenith 15", slug="zenith-15", category_id=c.id)
    db_session.add(p1)
    db_session.commit()

    # Direct database insertion with duplicate slug
    p2 = Product(name="Zenith 15 Second", slug="zenith-15", category_id=c.id)
    db_session.add(p2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_db_enforces_sku_code_uniqueness(db_session):
    c = Category(name="Audio", slug="audio")
    db_session.add(c)
    db_session.commit()

    p = Product(name="Headphones", slug="headphones", category_id=c.id)
    db_session.add(p)
    db_session.commit()

    s1 = SKU(product_id=p.id, sku_code="SKU-UNIQ-001", price_cents=1000, stock_quantity=5)
    db_session.add(s1)
    db_session.commit()

    # Duplicate SKU code directly in DB
    s2 = SKU(product_id=p.id, sku_code="SKU-UNIQ-001", price_cents=2000, stock_quantity=10)
    db_session.add(s2)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_db_enforces_negative_stock_check_constraint(db_session):
    c = Category(name="Audio", slug="audio")
    db_session.add(c)
    db_session.commit()

    p = Product(name="Headphones", slug="headphones", category_id=c.id)
    db_session.add(p)
    db_session.commit()

    # Negative stock inserted directly in DB
    invalid_sku = SKU(product_id=p.id, sku_code="SKU-NEG-STOCK", price_cents=5000, stock_quantity=-5)
    db_session.add(invalid_sku)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_db_enforces_negative_price_check_constraint(db_session):
    c = Category(name="Audio", slug="audio")
    db_session.add(c)
    db_session.commit()

    p = Product(name="Headphones", slug="headphones", category_id=c.id)
    db_session.add(p)
    db_session.commit()

    # Negative price inserted directly in DB
    invalid_sku = SKU(product_id=p.id, sku_code="SKU-NEG-PRICE", price_cents=-100, stock_quantity=10)
    db_session.add(invalid_sku)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()

def test_db_enforces_foreign_key_category_restrict(db_session):
    c = Category(name="Audio", slug="audio")
    db_session.add(c)
    db_session.commit()

    p = Product(name="Headphones", slug="headphones", category_id=c.id)
    db_session.add(p)
    db_session.commit()

    # Deleting category when product references it must fail due to ON DELETE RESTRICT
    db_session.delete(c)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()
