import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.main import app
from app.core.db import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_create_project():
    response = client.post("/api/v1/projects", json={"name": "Test Project", "description": "Testing project"})
    assert response.status_code == 200
    assert response.json()["name"] == "Test Project"
    assert "id" in response.json()

def test_create_target():
    proj_response = client.post("/api/v1/projects", json={"name": "P1"})
    proj_id = proj_response.json()["id"]

    targ_response = client.post("/api/v1/targets", json={"project_id": proj_id, "identifier": "example.com", "type": "domain"})
    assert targ_response.status_code == 200
    assert targ_response.json()["identifier"] == "example.com"

def test_upload_scan():
    proj_response = client.post("/api/v1/projects", json={"name": "P2"})
    proj_id = proj_response.json()["id"]

    targ_response = client.post("/api/v1/targets", json={"project_id": proj_id, "identifier": "test.com", "type": "domain"})
    targ_id = targ_response.json()["id"]

    files = {"file": ("scan.txt", b"open")}
    data = {"project_id": proj_id, "target_id": targ_id, "tool": "nmap"}

    response = client.post("/api/v1/scans/upload", files=files, data=data)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["findings_count"] > 0
