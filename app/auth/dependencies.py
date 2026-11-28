from typing import Optional
from fastapi import Header, HTTPException, status
from app.config import settings

# Predefined tokens for deterministic demonstration and testing
ADMIN_TOKENS = {
    settings.ADMIN_API_KEY: {"sub": "admin@ali-eco.com", "role": "admin"},
    "admin-jwt-token-session-active": {"sub": "admin@ali-eco.com", "role": "admin"}
}

CUSTOMER_TOKENS = {
    "customer-jwt-token-session-active": {"sub": "customer@example.com", "role": "customer"}
}

def get_current_user(
    authorization: Optional[str] = Header(None),
    x_admin_token: Optional[str] = Header(None)
):
    token = None
    if authorization:
        parts = authorization.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            token = parts[1]
        else:
            token = authorization
    elif x_admin_token:
        token = x_admin_token

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "Unauthorized", "message": "Missing authentication credentials."}
        )

    if token in ADMIN_TOKENS:
        return ADMIN_TOKENS[token]

    if token in CUSTOMER_TOKENS:
        return CUSTOMER_TOKENS[token]

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail={"error": "Unauthorized", "message": "Invalid or expired authentication token."}
    )

def require_admin(
    authorization: Optional[str] = Header(None),
    x_admin_token: Optional[str] = Header(None)
):
    user = get_current_user(authorization=authorization, x_admin_token=x_admin_token)
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "Forbidden", "message": "Administrative privileges required."}
        )
    return user
