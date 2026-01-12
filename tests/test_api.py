import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base
from app import models, deps

# Create test database
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override get_db dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[deps.get_db] = override_get_db

client = TestClient(app)


@pytest.fixture(scope="function")
def test_db():
    """Create fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_user(test_db):
    """Create a test user"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "Test@123",
            "role": "user",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def test_admin(test_db):
    """Create a test admin user"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "Admin@123",
            "role": "admin",
            "full_name": "Admin User"
        }
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def user_token(test_user):
    """Get authentication token for test user"""
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "Test@123"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def admin_token(test_admin):
    """Get authentication token for admin user"""
    response = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "Admin@123"}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


# ============ AUTHENTICATION TESTS ============

def test_read_root(test_db):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check(test_db):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user(test_db):
    """Test user registration"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "Pass@123",
            "role": "user",
            "full_name": "New User"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"


def test_login(test_user):
    """Test user login"""
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "Test@123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_create_book(test_user, user_token):
    """Test creating a book"""
    response = client.post(
        "/api/books/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Test Book",
            "author": "Test Author",
            "content": "Test content with sufficient length for validation purposes.",
            "tags": ["test"]
        }
    )
    assert response.status_code == 201


def test_get_books(test_user, user_token):
    """Test getting books"""
    response = client.get(
        "/api/books/",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
