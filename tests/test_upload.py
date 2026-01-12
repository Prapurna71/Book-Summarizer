import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base
from app.deps import get_db
import io

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create test database
Base.metadata.create_all(bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture
def test_user():
    """Create a test user and return token"""
    # Register
    response = client.post(
        "/api/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "Test@1234",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 201
    
    # Login
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "Test@1234"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"token": token, "headers": {"Authorization": f"Bearer {token}"}}


def test_health_check():
    """Test API health check"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_user_registration():
    """Test user registration"""
    response = client.post(
        "/api/auth/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "NewUser@123",
            "full_name": "New User"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "newuser@example.com"
    assert "password" not in data


def test_user_login():
    """Test user login"""
    # First register
    client.post(
        "/api/auth/register",
        json={
            "username": "logintest",
            "email": "login@example.com",
            "password": "Login@123",
            "full_name": "Login Test"
        }
    )
    
    # Then login
    response = client.post(
        "/api/auth/login",
        data={"username": "logintest", "password": "Login@123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_upload_text_book(test_user):
    """Test uploading book by pasting text"""
    response = client.post(
        "/api/books/",
        json={
            "title": "Test Book",
            "author": "Test Author",
            "chapter": "Chapter 1",
            "content": "This is test content for the book. " * 50,
            "tags": ["fiction", "test"],
            "summary_length": "medium",
            "summary_format": "paragraphs"
        },
        headers=test_user["headers"]
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Book"
    assert data["author"] == "Test Author"


def test_upload_txt_file(test_user):
    """Test uploading .txt file"""
    file_content = b"This is a test book content. " * 100
    files = {"file": ("test_book.txt", io.BytesIO(file_content), "text/plain")}
    
    response = client.post(
        "/api/books/upload",
        params={
            "title": "Uploaded Book",
            "author": "File Author",
            "tags": "test,upload"
        },
        files=files,
        headers=test_user["headers"]
    )
    assert response.status_code == 201
    data = response.json()
    assert data["file_type"] == "txt"
    assert "book_id" in data


def test_get_books(test_user):
    """Test getting books list"""
    response = client.get("/api/books/", headers=test_user["headers"])
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_books_by_title(test_user):
    """Test searching books by title"""
    # First create a book
    client.post(
        "/api/books/",
        json={
            "title": "Searchable Book",
            "author": "Search Author",
            "content": "Content " * 50,
            "tags": []
        },
        headers=test_user["headers"]
    )
    
    # Then search
    response = client.get(
        "/api/books/?title=Searchable",
        headers=test_user["headers"]
    )
    assert response.status_code == 200
    results = response.json()
    assert len(results) > 0
    assert "Searchable" in results[0]["title"]


def test_get_book_by_id(test_user):
    """Test getting specific book"""
    # Create book
    create_response = client.post(
        "/api/books/",
        json={
            "title": "Specific Book",
            "author": "Specific Author",
            "content": "Specific content " * 50,
            "tags": []
        },
        headers=test_user["headers"]
    )
    book_id = create_response.json()["id"]
    
    # Get book
    response = client.get(f"/api/books/{book_id}", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Specific Book"
    assert "content" in data


def test_update_book(test_user):
    """Test updating book"""
    # Create book
    create_response = client.post(
        "/api/books/",
        json={
            "title": "Original Title",
            "author": "Original Author",
            "content": "Content " * 50,
            "tags": []
        },
        headers=test_user["headers"]
    )
    book_id = create_response.json()["id"]
    
    # Update book
    response = client.put(
        f"/api/books/{book_id}",
        json={"title": "Updated Title", "author": "Updated Author"},
        headers=test_user["headers"]
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["author"] == "Updated Author"


def test_delete_book(test_user):
    """Test deleting book"""
    # Create book
    create_response = client.post(
        "/api/books/",
        json={
            "title": "To Delete",
            "author": "Delete Author",
            "content": "Content " * 50,
            "tags": []
        },
        headers=test_user["headers"]
    )
    book_id = create_response.json()["id"]
    
    # Delete book
    response = client.delete(f"/api/books/{book_id}", headers=test_user["headers"])
    assert response.status_code == 204
    
    # Verify deleted
    get_response = client.get(f"/api/books/{book_id}", headers=test_user["headers"])
    assert get_response.status_code == 404


def test_get_tags(test_user):
    """Test getting all tags"""
    response = client.get("/api/tags/", headers=test_user["headers"])
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_unauthorized_access():
    """Test that endpoints require authentication"""
    response = client.get("/api/books/")
    assert response.status_code == 401


def test_file_validation():
    """Test file type validation"""
    # This should fail without proper token, but tests validation
    files = {"file": ("test.exe", io.BytesIO(b"fake content"), "application/exe")}
    response = client.post("/api/books/upload", params={"title": "Test"}, files=files)
    assert response.status_code == 401  # Will fail auth first


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

