from fastapi import status

def test_create_product_success(client, admin_headers):
    # Setup category
    cat_resp = client.post("/api/v1/admin/categories", json={"name": "Audio", "slug": "audio"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    payload = {
        "name": "Wireless Studio Pro Headphones",
        "slug": "studio-pro-headphones",
        "description": "High-fidelity reference monitor headphones",
        "category_id": cat_id,
        "status": "draft",
        "specifications": {
            "driver_size": "50mm",
            "frequency_response": "10Hz-35kHz",
            "impedance_ohms": 32
        }
    }
    response = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == payload["name"]
    assert data["slug"] == payload["slug"]
    assert data["status"] == "draft"
    assert data["category_id"] == cat_id
    assert data["specifications"]["driver_size"] == "50mm"

def test_duplicate_product_slug_rejected(client, admin_headers):
    cat_resp = client.post("/api/v1/admin/categories", json={"name": "Laptops", "slug": "laptops"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    payload = {
        "name": "ProBook 14",
        "slug": "probook-14",
        "category_id": cat_id,
        "status": "draft"
    }
    r1 = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert r1.status_code == status.HTTP_201_CREATED

    # Duplicate slug
    r2 = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert r2.status_code == status.HTTP_409_CONFLICT
    assert r2.json()["error"] == "DuplicateSlug"

def test_product_with_invalid_category_rejected(client, admin_headers):
    payload = {
        "name": "Orphan Product",
        "slug": "orphan-product",
        "category_id": 999999,  # Non-existent
        "status": "draft"
    }
    response = client.post("/api/v1/admin/products", json=payload, headers=admin_headers)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"] == "InvalidCategory"

def test_publish_product_without_sellable_sku_rejected(client, admin_headers):
    cat_resp = client.post("/api/v1/admin/categories", json={"name": "Displays", "slug": "displays"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    # Create draft product without any SKUs
    p_resp = client.post("/api/v1/admin/products", json={
        "name": "UltraWide Monitor 34",
        "slug": "ultrawide-34",
        "category_id": cat_id,
        "status": "draft"
    }, headers=admin_headers)
    prod_id = p_resp.json()["id"]

    # Attempt to transition status to "published" without any SKUs
    patch_resp = client.patch(f"/api/v1/admin/products/{prod_id}", json={"status": "published"}, headers=admin_headers)
    assert patch_resp.status_code == status.HTTP_400_BAD_REQUEST
    assert patch_resp.json()["error"] == "CannotPublishWithoutSellableSKU"

def test_publish_product_with_valid_sku_succeeds(client, admin_headers):
    cat_resp = client.post("/api/v1/admin/categories", json={"name": "Keyboards", "slug": "keyboards"}, headers=admin_headers)
    cat_id = cat_resp.json()["id"]

    p_resp = client.post("/api/v1/admin/products", json={
        "name": "Compact Mechanical Keyboard",
        "slug": "compact-mech-kb",
        "category_id": cat_id,
        "status": "draft"
    }, headers=admin_headers)
    prod_id = p_resp.json()["id"]

    # Add valid sellable SKU with stock > 0
    sku_resp = client.post(f"/api/v1/admin/products/{prod_id}/skus", json={
        "sku_code": "KB-COMPACT-RED",
        "price_cents": 8999,
        "stock_quantity": 25,
        "attributes": {"Switch": "Red Linear"},
        "is_active": True
    }, headers=admin_headers)
    assert sku_resp.status_code == status.HTTP_201_CREATED

    # Now transition to published
    pub_resp = client.patch(f"/api/v1/admin/products/{prod_id}", json={"status": "published"}, headers=admin_headers)
    assert pub_resp.status_code == status.HTTP_200_OK
    assert pub_resp.json()["status"] == "published"
