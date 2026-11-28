import pytest
from fastapi import status

@pytest.fixture
def product_fixture(client, admin_headers):
    # Setup category and product
    cat_r = client.post("/api/v1/admin/categories", json={"name": "Audio", "slug": "audio"}, headers=admin_headers)
    cat_id = cat_r.json()["id"]

    prod_r = client.post("/api/v1/admin/products", json={
        "name": "Aura ANC Headphones",
        "slug": "aura-anc-headphones",
        "category_id": cat_id,
        "status": "draft"
    }, headers=admin_headers)
    prod_id = prod_r.json()["id"]

    # Add Variants: Color & Connectivity
    client.post(f"/api/v1/admin/products/{prod_id}/variants", json={
        "name": "Color",
        "options": ["Midnight Black", "Starlight Silver"]
    }, headers=admin_headers)

    client.post(f"/api/v1/admin/products/{prod_id}/variants", json={
        "name": "Connectivity",
        "options": ["Wireless Bluetooth", "Audiophile Wired"]
    }, headers=admin_headers)

    return prod_id

def test_add_valid_sku_success(client, admin_headers, product_fixture):
    prod_id = product_fixture
    payload = {
        "sku_code": "AUR-ANC-BLK-WL",
        "price_cents": 24999,
        "stock_quantity": 30,
        "attributes": {
            "Color": "Midnight Black",
            "Connectivity": "Wireless Bluetooth"
        },
        "is_active": True
    }
    resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["sku_code"] == "AUR-ANC-BLK-WL"
    assert data["price_cents"] == 24999
    assert data["price_formatted"] == "$249.99"
    assert data["stock_quantity"] == 30
    assert data["attributes"]["Color"] == "Midnight Black"

def test_duplicate_sku_code_rejected(client, admin_headers, product_fixture):
    prod_id = product_fixture
    payload = {
        "sku_code": "AUR-ANC-DUP",
        "price_cents": 19999,
        "stock_quantity": 10,
        "attributes": {
            "Color": "Midnight Black",
            "Connectivity": "Audiophile Wired"
        }
    }
    r1 = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert r1.status_code == status.HTTP_201_CREATED

    # Attempt to create duplicate SKU code
    r2 = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert r2.status_code == status.HTTP_409_CONFLICT
    assert r2.json()["error"] == "DuplicateSKU"

def test_invalid_variant_attribute_rejected(client, admin_headers, product_fixture):
    prod_id = product_fixture
    # 'Storage' is not a defined variant dimension for headphones
    payload = {
        "sku_code": "AUR-ANC-INVALID-ATTR",
        "price_cents": 19999,
        "stock_quantity": 10,
        "attributes": {
            "Storage": "512GB"
        }
    }
    resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert resp.json()["error"] == "InvalidVariantAttribute"

def test_invalid_variant_option_rejected(client, admin_headers, product_fixture):
    prod_id = product_fixture
    # 'Neon Green' is not a valid option for 'Color' (only Midnight Black or Starlight Silver)
    payload = {
        "sku_code": "AUR-ANC-NEON",
        "price_cents": 19999,
        "stock_quantity": 10,
        "attributes": {
            "Color": "Neon Green",
            "Connectivity": "Wireless Bluetooth"
        }
    }
    resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    assert resp.json()["error"] == "InvalidVariantOption"

def test_negative_price_rejected(client, admin_headers, product_fixture):
    prod_id = product_fixture
    payload = {
        "sku_code": "AUR-ANC-NEG-PRICE",
        "price_cents": -500,
        "stock_quantity": 10
    }
    resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_negative_stock_rejected(client, admin_headers, product_fixture):
    prod_id = product_fixture
    payload = {
        "sku_code": "AUR-ANC-NEG-STOCK",
        "price_cents": 19999,
        "stock_quantity": -1
    }
    resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json=payload, headers=admin_headers)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

def test_update_sku_patch(client, admin_headers, product_fixture):
    prod_id = product_fixture
    # Create SKU
    r = client.post(f"/api/v1/admin/products/{prod_id}/skus", json={
        "sku_code": "AUR-ANC-UPDATE-TEST",
        "price_cents": 24999,
        "stock_quantity": 20,
        "attributes": {"Color": "Midnight Black", "Connectivity": "Wireless Bluetooth"}
    }, headers=admin_headers)
    sku_id = r.json()["id"]

    # Patch price and stock
    patch_resp = client.patch(f"/api/v1/admin/skus/{sku_id}", json={
        "price_cents": 22999,
        "stock_quantity": 15,
        "is_active": False
    }, headers=admin_headers)
    assert patch_resp.status_code == status.HTTP_200_OK
    data = patch_resp.json()
    assert data["price_cents"] == 22999
    assert data["price_formatted"] == "$229.99"
    assert data["stock_quantity"] == 15
    assert data["is_active"] is False
