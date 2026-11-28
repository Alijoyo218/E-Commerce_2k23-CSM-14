from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, status
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    role: str
    email: str

@router.post("/login", response_model=LoginResponse)
def login(creds: LoginRequest):
    """
    Simulated authentication endpoint issuing tokens for administrative and customer roles.
    """
    if (creds.email in ["admin@stridevault.com", "admin@ali-eco.com"]) and creds.password == "AdminPassword123!":
        return LoginResponse(
            access_token=settings.ADMIN_API_KEY,
            token_type="Bearer",
            role="admin",
            email=creds.email
        )
    elif (creds.email in ["runner@stridevault.com", "customer@example.com"]) and creds.password == "CustomerPassword123!":
        return LoginResponse(
            access_token="customer-jwt-token-session-active",
            token_type="Bearer",
            role="customer",
            email=creds.email
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "InvalidCredentials", "message": "Invalid email or password."}
        )
