from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError
from app.config import settings
from app.database import engine, Base
from app.routers import admin_categories, admin_products, admin_skus, auth

# Initialize tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ALI_ECO Catalog API",
    description="Sprint 2 Catalog Data Foundation API for E-Commerce. Provides robust category hierarchy, product management, variant combinations, and SKU inventory control.",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Standardized HTTP Exception Handler (unwraps detail dict to root JSON)
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "HttpException", "message": str(exc.detail)}
    )

# Standardized DB Integrity Error Handler (replaces 500 tracebacks with 409/400 client errors)
@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    orig = str(exc.orig).lower()
    if "unique constraint" in orig or "unique" in orig:
        field = "resource"
        if "slug" in orig:
            field = "slug"
        elif "sku_code" in orig:
            field = "sku_code"
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": "DuplicateConflict",
                "message": f"Database integrity violation: A record with this {field} already exists.",
                "detail": str(exc.orig)
            }
        )
    elif "check constraint" in orig:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "ConstraintViolation",
                "message": "Database integrity violation: Value violates non-negative or domain constraint.",
                "detail": str(exc.orig)
            }
        )
    elif "foreign key constraint" in orig:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": "ForeignKeyViolation",
                "message": "Referenced entity does not exist or deletion violates foreign key restrict rule.",
                "detail": str(exc.orig)
            }
        )
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "DatabaseIntegrityError",
            "message": "A database integrity error occurred.",
            "detail": str(exc.orig)
        }
    )

# Standardized Validation Error Handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        field = ".".join(str(loc) for loc in err.get("loc", []))
        errors.append({
            "field": field,
            "message": err.get("msg"),
            "type": err.get("type")
        })
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "ValidationError",
            "message": "The submitted payload failed validation checks.",
            "detail": errors
        }
    )

# Include Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(admin_categories.router, prefix=settings.API_V1_STR)
app.include_router(admin_products.router, prefix=settings.API_V1_STR)
app.include_router(admin_skus.router, prefix=settings.API_V1_STR)

@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "sprint": "Sprint 2 - Catalog Data Foundation"
    }
