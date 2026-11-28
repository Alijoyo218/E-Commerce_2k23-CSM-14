import os
from pydantic import BaseModel

class Settings(BaseModel):
    APP_NAME: str = "ALI_ECO Catalog API"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./catalog.db")
    ADMIN_API_KEY: str = os.getenv("ADMIN_API_KEY", "admin-secret-token-key-2k23csm14")
    API_V1_STR: str = "/api/v1"

settings = Settings()
