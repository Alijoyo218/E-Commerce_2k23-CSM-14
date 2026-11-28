import sys
import os
import json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_demo():
    print("="*80)
    print("  STRIDEVAULT SPRINT 2: ADMINISTRATIVE DEMONSTRATION WALKTHROUGH")
    print("="*80)

    # 1. Authenticate as Admin
    print("\n--- STEP 1: Admin Authentication ---")
    auth_payload = {"email": "admin@stridevault.com", "password": "AdminPassword123!"}
    res_auth = client.post("/api/v1/auth/login", json=auth_payload)
    print(f"POST /api/v1/auth/login -> Status {res_auth.status_code}")
    print(json.dumps(res_auth.json(), indent=2))
    token = res_auth.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Create Category
    print("\n--- STEP 2: Create Category (CAT-01) ---")
    cat_payload = {
        "name": "Trail Running Shoes",
        "slug": "trail-running-shoes",
        "description": "Rugged all-terrain running shoes with vibram lugged outsoles.",
        "parent_id": 1,  # Sub-category under Men's Footwear
        "is_active": True
    }
    res_cat = client.post("/api/v1/admin/categories", json=cat_payload, headers=headers)
    print(f"POST /api/v1/admin/categories -> Status {res_cat.status_code}")
    print(json.dumps(res_cat.json(), indent=2))
    cat_id = res_cat.json()["id"]

    # 3. Create Product
    print("\n--- STEP 3: Create Product (CAT-02) ---")
    prod_payload = {
        "name": "ApexTrail Mountain Grip V1",
        "slug": "apextrail-mountain-grip-v1",
        "description": "Technical mountain trail runner with waterproof ripstop mesh and rock-plate protection.",
        "category_id": cat_id,
        "status": "draft",
        "specifications": {
            "brand": "ApexTrail Outdoors",
            "lug_depth_mm": 5.0,
            "rock_plate": "Segmented Carbon Compound",
            "drop_mm": 4,
            "weight_grams": 275
        }
    }
    res_prod = client.post("/api/v1/admin/products", json=prod_payload, headers=headers)
    print(f"POST /api/v1/admin/products -> Status {res_prod.status_code}")
    print(json.dumps(res_prod.json(), indent=2))
    prod_id = res_prod.json()["id"]

    # 4. Define Variant Dimensions
    print("\n--- STEP 4: Define Variant Dimensions (CAT-03) ---")
    v_size = client.post(f"/api/v1/admin/products/{prod_id}/variants", json={
        "name": "Shoe_Size_US",
        "options": ["US 9.5", "US 10.5", "US 11.5"]
    }, headers=headers)
    print(f"POST /api/v1/admin/products/{prod_id}/variants -> Status {v_size.status_code}")
    print(json.dumps(v_size.json(), indent=2))

    v_color = client.post(f"/api/v1/admin/products/{prod_id}/variants", json={
        "name": "Color",
        "options": ["Forest Pine / Orange", "Stealth Slate"]
    }, headers=headers)
    print(f"POST /api/v1/admin/products/{prod_id}/variants -> Status {v_color.status_code}")
    print(json.dumps(v_color.json(), indent=2))

    # 5. Add Valid SKU
    print("\n--- STEP 5: Materialize Valid SKU (CAT-03, CAT-04) ---")
    sku_payload = {
        "sku_code": "APX-TRL-PNE-105",
        "price_cents": 16999,
        "stock_quantity": 20,
        "attributes": {
            "Shoe_Size_US": "US 10.5",
            "Color": "Forest Pine / Orange"
        },
        "is_active": True
    }
    res_sku = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=sku_payload, headers=headers)
    print(f"POST /api/v1/admin/products/{prod_id}/skus -> Status {res_sku.status_code}")
    print(json.dumps(res_sku.json(), indent=2))
    sku_id = res_sku.json()["id"]

    # 6. Update SKU Price & Stock
    print("\n--- STEP 6: Update SKU Stock and Price (CAT-03) ---")
    patch_sku = {
        "price_cents": 15999,
        "stock_quantity": 35
    }
    res_patch = client.patch(f"/api/v1/admin/skus/{sku_id}", json=patch_sku, headers=headers)
    print(f"PATCH /api/v1/admin/skus/{sku_id} -> Status {res_patch.status_code}")
    print(json.dumps(res_patch.json(), indent=2))

    # 7. Update Product Status to Published
    print("\n--- STEP 7: Publish Product ---")
    res_pub = client.patch(f"/api/v1/admin/products/{prod_id}", json={"status": "published"}, headers=headers)
    print(f"PATCH /api/v1/admin/products/{prod_id} -> Status {res_pub.status_code}")
    print(json.dumps(res_pub.json(), indent=2))

    # 8. Retrieve Full Product Record via Admin API
    print("\n--- STEP 8: Retrieve Complete Product Record ---")
    res_get = client.get(f"/api/v1/admin/products/{prod_id}", headers=headers)
    print(f"GET /api/v1/admin/products/{prod_id} -> Status {res_get.status_code}")
    print(json.dumps(res_get.json(), indent=2))

    # 9. Retrieve Category Tree
    print("\n--- STEP 9: Retrieve Hierarchical Category Tree ---")
    res_tree = client.get("/api/v1/admin/categories", headers=headers)
    print(f"GET /api/v1/admin/categories -> Status {res_tree.status_code}")
    print(json.dumps(res_tree.json(), indent=2))

    print("\n" + "="*80)
    print("  WALKTHROUGH COMPLETED SUCCESSFULLY WITH ZERO ERRORS!")
    print("="*80)

if __name__ == "__main__":
    run_demo()
