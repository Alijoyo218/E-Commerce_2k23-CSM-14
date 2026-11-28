import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import text as sa_text
from app.database import engine, SessionLocal, Base
from app.models.category import Category
from app.models.product import Product
from app.models.variant import Variant
from app.models.sku import SKU
from app.models.asset import Asset
from app.models.user import User

def seed_database():
    print("==========================================================")
    print("  StrideVault: Seeding Catalog Data Foundation (Sprint 2) ")
    print("==========================================================")
    with engine.connect() as conn:
        conn.execute(sa_text("PRAGMA foreign_keys = OFF;"))
        Base.metadata.drop_all(bind=conn)
        Base.metadata.create_all(bind=conn)
        conn.execute(sa_text("PRAGMA foreign_keys = ON;"))
        conn.commit()

    db = SessionLocal()
    try:
        print("\n[1] Seeding Authenticated Users (RBAC)...")
        admin_user = User(
            email="admin@stridevault.com",
            password_hash="$2b$12$eA3n3u3a1j3x4examplehashforadminstridevault",
            role="admin",
            is_active=True
        )
        customer_user = User(
            email="runner@stridevault.com",
            password_hash="$2b$12$eA3n3u3a1j3x4examplehashforcustomerstridevault",
            role="customer",
            is_active=True
        )
        db.add_all([admin_user, customer_user])
        db.commit()
        print(f"  -> Admin User: {admin_user.email} (Role: {admin_user.role})")
        print(f"  -> Customer User: {customer_user.email} (Role: {customer_user.role})")

        print("\n[2] Seeding Two-Level Category Tree (CAT-01)...")
        # Level 1 Root Categories
        cat_mens = Category(
            name="Men's Footwear",
            slug="mens-footwear",
            description="High-performance athletic, road, and lifestyle footwear engineered for men.",
            parent_id=None,
            is_active=True
        )
        cat_womens = Category(
            name="Women's Footwear",
            slug="womens-footwear",
            description="Precision-engineered running shoes, performance trainers, and lifestyle sneakers for women.",
            parent_id=None,
            is_active=True
        )
        db.add_all([cat_mens, cat_womens])
        db.commit()
        db.refresh(cat_mens)
        db.refresh(cat_womens)

        # Level 2 Sub-categories (Parent-child hierarchy)
        cat_road_running = Category(
            name="Road Running Shoes",
            slug="mens-road-running",
            description="Carbon-plated marathon racers and high-mileage daily training shoes.",
            parent_id=cat_mens.id,
            is_active=True
        )
        cat_lifestyle_sneakers = Category(
            name="Lifestyle & Casual Sneakers",
            slug="womens-lifestyle-sneakers",
            description="Heritage streetwear sneakers with premium leather and vulcanized rubber construction.",
            parent_id=cat_womens.id,
            is_active=True
        )
        db.add_all([cat_road_running, cat_lifestyle_sneakers])
        db.commit()
        db.refresh(cat_road_running)
        db.refresh(cat_lifestyle_sneakers)
        print(f"  -> Level 1: '{cat_mens.name}' (id={cat_mens.id}) -> Level 2: '{cat_road_running.name}' (id={cat_road_running.id})")
        print(f"  -> Level 1: '{cat_womens.name}' (id={cat_womens.id}) -> Level 2: '{cat_lifestyle_sneakers.name}' (id={cat_lifestyle_sneakers.id})")

        print("\n[3] Seeding Three Representative Products (CAT-02)...")
        # Product 1: Multi-variant Road Racer with intentional unavailable combination
        p1 = Product(
            name="StrideFlow CloudRunner Carbon",
            slug="strideflow-cloudrunner-carbon",
            description="Flagship marathon road racing shoe with custom nitrogen-infused supercritical foam and full-length curved carbon fiber propulsion plate.",
            category_id=cat_road_running.id,
            status="published",
            specifications={
                "brand": "StrideVault Performance Lab",
                "drop_mm": 8,
                "stack_height_heel_mm": 39.5,
                "cushioning": "Maximal Supercritical PEBA",
                "propulsion": "Full-length S-Curved Carbon Fiber Plate",
                "weight_grams": 212,
                "closure": "Lace-up LockDown System",
                "terrain": "Road & Marathon Pavement"
            }
        )
        # Product 2: Multi-variant Daily Trainer
        p2 = Product(
            name="AeroTempo Elite Marathoner",
            slug="aerotempo-elite-marathoner",
            description="Featherweight racing flat engineered for 5K to half-marathon distances with high energy return.",
            category_id=cat_road_running.id,
            status="published",
            specifications={
                "brand": "AeroTempo Athletics",
                "drop_mm": 6,
                "weight_grams": 178,
                "upper": "AtomWeave Single-Layer Mesh",
                "outsole": "Liquid Rubber Traction Web"
            }
        )
        # Product 3: Single-SKU Heritage Sneaker
        p3 = Product(
            name="NovaStride Urban Retro Sneaker",
            slug="novastride-urban-retro",
            description="Heritage low-top lifestyle sneaker crafted from full-grain Italian calfskin leather with gum rubber cupsole.",
            category_id=cat_lifestyle_sneakers.id,
            status="published",
            specifications={
                "brand": "NovaStride Originals",
                "material": "Full-Grain Italian Calfskin Leather",
                "lining": "Breathable Organic Cotton",
                "outsole": "Vulcanized Natural Gum Rubber"
            }
        )
        db.add_all([p1, p2, p3])
        db.commit()
        db.refresh(p1)
        db.refresh(p2)
        db.refresh(p3)
        print(f"  -> Product 1: {p1.name} (id={p1.id}, category_id={p1.category_id})")
        print(f"  -> Product 2: {p2.name} (id={p2.id}, category_id={p2.category_id})")
        print(f"  -> Product 3: {p3.name} (id={p3.id}, category_id={p3.category_id})")

        print("\n[4] Seeding Product Variants (Dimensions & Options)...")
        # Product 1 Variants: Colorway & US Shoe Size
        v1_color = Variant(
            product_id=p1.id,
            name="Color",
            options=["Obsidian Black", "Solar Volt"]
        )
        v1_size = Variant(
            product_id=p1.id,
            name="Shoe_Size_US",
            options=["US 9.0", "US 10.0", "US 11.5"]
        )
        # Product 2 Variants: US Shoe Size
        v2_size = Variant(
            product_id=p2.id,
            name="Shoe_Size_US",
            options=["US 9.5", "US 10.5"]
        )
        db.add_all([v1_color, v1_size, v2_size])
        db.commit()
        print(f"  -> Product 1 Defined Dimensions: 'Color' {v1_color.options} and 'Shoe_Size_US' {v1_size.options}")
        print(f"  -> Product 2 Defined Dimensions: 'Shoe_Size_US' {v2_size.options}")

        print("\n[5] Seeding Valid SKUs & Demonstrating CAT-04 (Omitted Combinations)...")
        # Product 1 has 2 Colors x 3 Sizes = 6 theoretical matrix cells.
        # We materialize 3 genuine valid combinations:
        #  1. Obsidian Black + US 9.0  -> SKU: STR-CR-BLK-090 ($219.99, Stock: 18)
        #  2. Obsidian Black + US 10.0 -> SKU: STR-CR-BLK-100 ($219.99, Stock: 24)
        #  3. Solar Volt     + US 10.0 -> SKU: STR-CR-VLT-100 ($219.99, Stock: 14)
        #  4. INTENTIONALLY UNAVAILABLE:
        #     Combination {'Color': 'Obsidian Black', 'Shoe_Size_US': 'US 11.5'} is NOT produced by the manufacturer.
        #     Under CAT-04, this missing combination is NOT created as a fake or zero-stock SKU!
        sku1_1 = SKU(
            product_id=p1.id,
            sku_code="STR-CR-BLK-090",
            price_cents=21999,  # $219.99 in minor units
            stock_quantity=18,
            attributes={"Color": "Obsidian Black", "Shoe_Size_US": "US 9.0"},
            is_active=True
        )
        sku1_2 = SKU(
            product_id=p1.id,
            sku_code="STR-CR-BLK-100",
            price_cents=21999,  # $219.99
            stock_quantity=24,
            attributes={"Color": "Obsidian Black", "Shoe_Size_US": "US 10.0"},
            is_active=True
        )
        sku1_3 = SKU(
            product_id=p1.id,
            sku_code="STR-CR-VLT-100",
            price_cents=21999,  # $219.99
            stock_quantity=14,
            attributes={"Color": "Solar Volt", "Shoe_Size_US": "US 10.0"},
            is_active=True
        )

        # Product 2 SKUs:
        sku2_1 = SKU(
            product_id=p2.id,
            sku_code="AER-MAR-095",
            price_cents=24999,  # $249.99
            stock_quantity=16,
            attributes={"Shoe_Size_US": "US 9.5"},
            is_active=True
        )
        sku2_2 = SKU(
            product_id=p2.id,
            sku_code="AER-MAR-105",
            price_cents=24999,  # $249.99
            stock_quantity=8,
            attributes={"Shoe_Size_US": "US 10.5"},
            is_active=True
        )

        # Product 3 SKU:
        sku3_1 = SKU(
            product_id=p3.id,
            sku_code="NOV-RET-W070",
            price_cents=12999,  # $129.99
            stock_quantity=35,
            attributes={"Shoe_Size_US": "US 7.0 Women", "Color": "Chalk White / Gum"},
            is_active=True
        )

        db.add_all([sku1_1, sku1_2, sku1_3, sku2_1, sku2_2, sku3_1])
        db.commit()

        print(f"  -> SKU {sku1_1.sku_code}: Price ${sku1_1.price_cents/100:.2f} | Stock: {sku1_1.stock_quantity} | Attrs: {sku1_1.attributes}")
        print(f"  -> SKU {sku1_2.sku_code}: Price ${sku1_2.price_cents/100:.2f} | Stock: {sku1_2.stock_quantity} | Attrs: {sku1_2.attributes}")
        print(f"  -> SKU {sku1_3.sku_code}: Price ${sku1_3.price_cents/100:.2f} | Stock: {sku1_3.stock_quantity} | Attrs: {sku1_3.attributes}")
        print("  -> CAT-04 DEMONSTRATION: Combination {'Color': 'Obsidian Black', 'Shoe_Size_US': 'US 11.5'} is INTENTIONALLY UNAVAILABLE and NOT inserted as a fake or zero-stock SKU.")
        print(f"  -> SKU {sku2_1.sku_code}: Price ${sku2_1.price_cents/100:.2f} | Stock: {sku2_1.stock_quantity} | Attrs: {sku2_1.attributes}")
        print(f"  -> SKU {sku2_2.sku_code}: Price ${sku2_2.price_cents/100:.2f} | Stock: {sku2_2.stock_quantity} | Attrs: {sku2_2.attributes}")
        print(f"  -> SKU {sku3_1.sku_code}: Price ${sku3_1.price_cents/100:.2f} | Stock: {sku3_1.stock_quantity} | Attrs: {sku3_1.attributes}")

        print("\n[6] Seeding Media Assets...")
        a1 = Asset(
            product_id=p1.id,
            sku_id=sku1_1.id,
            storage_key_or_url="https://assets.stridevault.com/shoes/cloudrunner-carbon/black-lateral.webp",
            role="hero",
            alt_text="Lateral profile view of StrideFlow CloudRunner Carbon in Obsidian Black",
            sort_order=1
        )
        a2 = Asset(
            product_id=p1.id,
            sku_id=sku1_3.id,
            storage_key_or_url="https://assets.stridevault.com/shoes/cloudrunner-carbon/volt-sole.webp",
            role="gallery",
            alt_text="Carbon plate outsole view of StrideFlow CloudRunner in Solar Volt",
            sort_order=2
        )
        db.add_all([a1, a2])
        db.commit()
        print(f"  -> Asset: {a1.role} for SKU {sku1_1.sku_code} ({a1.storage_key_or_url})")
        print(f"  -> Asset: {a2.role} for SKU {sku1_3.sku_code} ({a2.storage_key_or_url})")

        print("\n==========================================================")
        print("  StrideVault Sprint 2 Seed Database Completed Successfully! ")
        print("==========================================================")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
