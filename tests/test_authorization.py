from fastapi import status

def test_unauthenticated_request_rejected(client):
    payload = {"name": "Audio", "slug": "audio"}
    response = client.post("/api/v1/admin/categories", json=payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"] == "Unauthorized"

def test_invalid_token_rejected(client):
    headers = {"Authorization": "Bearer invalid-tampered-token-xyz"}
    response = client.post("/api/v1/admin/categories", json={"name": "Audio", "slug": "audio"}, headers=headers)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"] == "Unauthorized"

def test_customer_role_forbidden_on_admin_endpoint(client, customer_headers):
    # Customer tries to create category
    response = client.post("/api/v1/admin/categories", json={"name": "Audio", "slug": "audio"}, headers=customer_headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"] == "Forbidden"

    # Customer tries to list admin products
    p_response = client.get("/api/v1/admin/products", headers=customer_headers)
    assert p_response.status_code == status.HTTP_403_FORBIDDEN
    assert p_response.json()["error"] == "Forbidden"

def test_admin_login_and_access_flow(client):
    # Login as admin
    login_resp = client.post("/api/v1/auth/login", json={
        "email": "admin@ali-eco.com",
        "password": "AdminPassword123!"
    })
    assert login_resp.status_code == status.HTTP_200_OK
    token = login_resp.json()["access_token"]
    assert login_resp.json()["role"] == "admin"

    # Use received token to perform administrative write operation
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = client.post("/api/v1/admin/categories", json={
        "name": "Smart Home",
        "slug": "smart-home"
    }, headers=headers)
    assert create_resp.status_code == status.HTTP_201_CREATED
    assert create_resp.json()["slug"] == "smart-home"
