from fastapi import status

def test_create_category_success(client, admin_headers):
    payload = {
        "name": "Electronics",
        "slug": "electronics",
        "description": "Consumer electronics devices",
        "is_active": True
    }
    response = client.post("/api/v1/admin/categories", json=payload, headers=admin_headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Electronics"
    assert data["slug"] == "electronics"
    assert data["parent_id"] is None
    assert "id" in data

def test_create_category_hierarchy(client, admin_headers):
    # Root
    root_resp = client.post("/api/v1/admin/categories", json={
        "name": "Audio",
        "slug": "audio"
    }, headers=admin_headers)
    assert root_resp.status_code == status.HTTP_201_CREATED
    root_id = root_resp.json()["id"]

    # Child
    child_resp = client.post("/api/v1/admin/categories", json={
        "name": "Headphones",
        "slug": "headphones",
        "parent_id": root_id
    }, headers=admin_headers)
    assert child_resp.status_code == status.HTTP_201_CREATED
    assert child_resp.json()["parent_id"] == root_id

    # Retrieve tree
    tree_resp = client.get("/api/v1/admin/categories", headers=admin_headers)
    assert tree_resp.status_code == status.HTTP_200_OK
    tree = tree_resp.json()
    audio_node = next(c for c in tree if c["id"] == root_id)
    assert len(audio_node["children"]) == 1
    assert audio_node["children"][0]["slug"] == "headphones"

def test_duplicate_category_slug_rejected(client, admin_headers):
    payload = {"name": "Smartphones", "slug": "smartphones"}
    r1 = client.post("/api/v1/admin/categories", json=payload, headers=admin_headers)
    assert r1.status_code == status.HTTP_201_CREATED

    # Attempt duplicate slug
    r2 = client.post("/api/v1/admin/categories", json=payload, headers=admin_headers)
    assert r2.status_code == status.HTTP_409_CONFLICT
    assert r2.json()["error"] == "DuplicateSlug"

def test_prevent_self_parent_cycle(client, admin_headers):
    # Create category
    r = client.post("/api/v1/admin/categories", json={"name": "Gaming", "slug": "gaming"}, headers=admin_headers)
    cat_id = r.json()["id"]

    # Attempt to set parent to itself
    patch_resp = client.patch(f"/api/v1/admin/categories/{cat_id}", json={"parent_id": cat_id}, headers=admin_headers)
    assert patch_resp.status_code == status.HTTP_400_BAD_REQUEST
    assert patch_resp.json()["error"] == "CycleDetected"

def test_prevent_indirect_cycle(client, admin_headers):
    # A -> B -> C
    r_a = client.post("/api/v1/admin/categories", json={"name": "A", "slug": "cat-a"}, headers=admin_headers)
    a_id = r_a.json()["id"]

    r_b = client.post("/api/v1/admin/categories", json={"name": "B", "slug": "cat-b", "parent_id": a_id}, headers=admin_headers)
    b_id = r_b.json()["id"]

    r_c = client.post("/api/v1/admin/categories", json={"name": "C", "slug": "cat-c", "parent_id": b_id}, headers=admin_headers)
    c_id = r_c.json()["id"]

    # Try setting A's parent to C (creates cycle A -> B -> C -> A)
    patch_resp = client.patch(f"/api/v1/admin/categories/{a_id}", json={"parent_id": c_id}, headers=admin_headers)
    assert patch_resp.status_code == status.HTTP_400_BAD_REQUEST
    assert patch_resp.json()["error"] == "CycleDetected"

def test_delete_category_with_products_restricted(client, admin_headers):
    # Create category
    cat_r = client.post("/api/v1/admin/categories", json={"name": "Peripherals", "slug": "peripherals"}, headers=admin_headers)
    cat_id = cat_r.json()["id"]

    # Create product in category
    prod_r = client.post("/api/v1/admin/products", json={
        "name": "Mechanical Keyboard",
        "slug": "mech-keyboard",
        "category_id": cat_id,
        "status": "draft"
    }, headers=admin_headers)
    assert prod_r.status_code == status.HTTP_201_CREATED

    # Attempt to delete category
    del_r = client.delete(f"/api/v1/admin/categories/{cat_id}", headers=admin_headers)
    assert del_r.status_code == status.HTTP_409_CONFLICT
    assert del_r.json()["error"] == "CategoryNotEmpty"
