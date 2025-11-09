"""
Tests for meeting API endpoints.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db, Base
from app.models import User


# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db_session():
    """Create a test database session."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Create demo user
    user = User(id=1, email="test@example.com", name="Test User")
    db.add(user)
    db.commit()
    
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """Create a test client."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_meetings_empty(client):
    """Test listing meetings when none exist."""
    response = client.get("/api/meetings")
    assert response.status_code == 200
    assert response.json() == []


def test_create_meeting_invalid_file(client):
    """Test creating meeting with invalid file type."""
    response = client.post(
        "/api/meetings",
        data={"title": "Test Meeting", "participants": ""},
        files={"audio_file": ("test.txt", b"not an audio file", "text/plain")}
    )
    assert response.status_code == 400


def test_get_meeting_not_found(client):
    """Test getting a non-existent meeting."""
    response = client.get("/api/meetings/999")
    assert response.status_code == 404

