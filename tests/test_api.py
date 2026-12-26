import pytest
from fastapi.testclient import TestClient

from app import create_app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("APP_CONFIG", raising=False)
    return TestClient(create_app())


def state(client):
    response = client.get("/state")
    assert response.status_code == 200
    return response.json()


def reserve(client, rid, quantity, sku="A"):
    data = {"id": rid, "sku": sku, "quantity": quantity}
    return client.post("/reservations", json=data)


def error(response, status, code):
    assert response.status_code == status
    assert response.json() == {"detail": code}


def test_scenario(client):
    assert state(client) == {"available": {"A": 5}, "active_ids": []}
    result = reserve(client, "r1", 5)
    assert result.status_code == 201
    assert result.json() == {"id": "r1"}
    before = state(client)
    assert before == {"available": {"A": 0}, "active_ids": ["r1"]}
    error(reserve(client, "r2", 1), 409, "insufficient_stock")
    assert state(client) == before
    result = client.delete("/reservations/r1")
    assert result.status_code == 204
    assert result.content == b""
    assert state(client) == {"available": {"A": 5}, "active_ids": []}
    result = reserve(client, "r2", 1)
    assert result.status_code == 201
    assert result.json() == {"id": "r2"}
    assert state(client) == {"available": {"A": 4}, "active_ids": ["r2"]}


@pytest.mark.parametrize("sku,qty,status,code", [
    ("B", 0, 404, "unknown_sku"),
    ("A", 0, 422, "invalid_quantity"),
    ("A", -1, 422, "invalid_quantity"),
    ("A", 6, 409, "insufficient_stock"),
])
def test_failure(client, sku, qty, status, code):
    before = state(client)
    error(reserve(client, "r", qty, sku), status, code)
    assert state(client) == before
    result = reserve(client, "r", 1)
    assert result.status_code == 201
    assert result.json() == {"id": "r"}


def test_used_id(client):
    result = reserve(client, "r", 1)
    assert result.status_code == 201
    assert result.json() == {"id": "r"}
    before = state(client)
    error(reserve(client, "r", 0, "B"), 409, "duplicate_id")
    assert state(client) == before
    assert client.delete("/reservations/r").status_code == 204
    before = state(client)
    error(reserve(client, "r", 1), 409, "duplicate_id")
    assert state(client) == before
    error(client.delete("/reservations/r"), 404, "not_active")
    assert state(client) == before


@pytest.mark.parametrize("body", ['{"id":"r","sku":"A"}', '{'])
def test_bad_input(client, body):
    before = state(client)
    result = client.post("/reservations", content=body,
                         headers={"Content-Type": "application/json"})
    assert result.status_code == 422
    assert isinstance(result.json()["detail"], list)
    assert state(client) == before


def test_config(tmp_path, monkeypatch):
    path = tmp_path / "config.json"
    path.write_text('{"stock":{"B":9}}', encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(path))
    assert state(TestClient(create_app())) == {"available": {"B": 9}, "active_ids": []}


def test_multiple_reservations(client):
    result = reserve(client, "z", 2)
    assert result.status_code == 201
    assert result.json() == {"id": "z"}
    result = reserve(client, "a", 3)
    assert result.status_code == 201
    assert result.json() == {"id": "a"}
    assert state(client) == {"available": {"A": 0}, "active_ids": ["a", "z"]}
    assert client.delete("/reservations/z").status_code == 204
    assert state(client) == {"available": {"A": 2}, "active_ids": ["a"]}


def test_unknown_reservation(client):
    before = state(client)
    error(client.delete("/reservations/missing"), 404, "not_active")
    assert state(client) == before
