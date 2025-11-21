import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import init_db, get_db, SessionLocal
from app.models import ContentJobRequest

client = TestClient(app)

@pytest.fixture(scope="function")
def db_session():
    init_db()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_create_job():
    response = client.post(
        "/api/jobs",
        json={
            "topic": "test topic",
            "target_word_count": 1500,
            "language": "en"
        }
    )
    assert response.status_code == 201
    assert "job" in response.json()
    assert response.json()["job"]["topic"] == "test topic"
    assert response.json()["job"]["status"] == "pending"

def test_get_job_not_found():
    response = client.get("/api/jobs/nonexistent")
    assert response.status_code == 404

def test_list_jobs():
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert "jobs" in response.json()
    assert "total" in response.json()

def test_create_job_validation():
    response = client.post(
        "/api/jobs",
        json={
            "topic": "ab",
            "target_word_count": 1500
        }
    )
    assert response.status_code == 422

def test_create_job_word_count_validation():
    response = client.post(
        "/api/jobs",
        json={
            "topic": "test topic",
            "target_word_count": 100
        }
    )
    assert response.status_code == 422

