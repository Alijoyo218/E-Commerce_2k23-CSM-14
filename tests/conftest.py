import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, text as sa_text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.config import settings

# In-memory SQLite database with StaticPool
TEST_DATABASE_URL = "sqlite:///:memory:"

engine_test = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

# Enforce foreign key constraints in SQLite for tests
@event.listens_for(engine_test, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

# Create tables once
Base.metadata.create_all(bind=engine_test)

@pytest.fixture(autouse=True)
def clean_database():
    yield
    # Clean up all table contents cleanly between tests
    with engine_test.connect() as conn:
        conn.execute(sa_text("PRAGMA foreign_keys = OFF;"))
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(sa_text(f"DELETE FROM {table.name};"))
        conn.execute(sa_text("PRAGMA foreign_keys = ON;"))
        conn.commit()

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_headers():
    return {"Authorization": f"Bearer {settings.ADMIN_API_KEY}"}

@pytest.fixture
def customer_headers():
    return {"Authorization": "Bearer customer-jwt-token-session-active"}
