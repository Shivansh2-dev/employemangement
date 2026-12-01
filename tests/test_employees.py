import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app import main as main_module


@pytest.fixture
def client(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=test_engine, autoflush=False, autocommit=False
    )
    monkeypatch.setattr(main_module, "engine", test_engine)
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    main_module.app.dependency_overrides[get_db] = override_get_db
    with TestClient(main_module.app) as test_client:
        yield test_client
    main_module.app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_employee_crud(client):
    employee_data = {
        "name": "Ada Lovelace",
        "age": 36,
        "salary": 125000,
        "design": "Engineer",
    }

    created = client.post("/api/v1/employees", json=employee_data)
    assert created.status_code == 201
    eid = created.json()["eid"]
    assert created.json()["name"] == employee_data["name"]
    assert client.get("/api/v1/employees").json()[0]["eid"] == eid
    assert client.get(f"/api/v1/employees/{eid}").status_code == 200

    updated_data = {**employee_data, "design": "Principal Engineer"}
    updated = client.put(f"/api/v1/employees/{eid}", json=updated_data)
    assert updated.status_code == 200
    assert updated.json()["design"] == "Principal Engineer"

    assert client.delete(f"/api/v1/employees/{eid}").status_code == 204
    assert client.get(f"/api/v1/employees/{eid}").status_code == 404


def test_validation_and_delete_all(client):
    invalid = client.post(
        "/api/v1/employees",
        json={"name": " ", "age": 12, "salary": -1, "design": "Engineer"},
    )
    assert invalid.status_code == 422

    for name in ("Grace Hopper", "Katherine Johnson"):
        response = client.post(
            "/api/v1/employees",
            json={"name": name, "age": 40, "salary": 90000, "design": "Analyst"},
        )
        assert response.status_code == 201

    assert client.delete("/api/v1/employees").json() == {"deleted": 2}
    assert client.get("/api/v1/employees").json() == []


def test_swagger_documentation_is_available(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert "/api/v1/employees/{eid}" in response.json()["paths"]