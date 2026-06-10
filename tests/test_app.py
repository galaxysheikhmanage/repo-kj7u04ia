import json
import pytest
from src.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_create_and_get_user(client):
    resp = client.post(
        "/api/users",
        data=json.dumps({"name": "Alice", "email": "alice@example.com"}),
        content_type="application/json",
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["status"] == "success"
    assert data["data"]["name"] == "Alice"

    user_id = data["data"]["id"]
    resp = client.get(f"/api/users/{user_id}")
    assert resp.status_code == 200
    assert resp.get_json()["data"]["email"] == "alice@example.com"


def test_list_users_pagination(client):
    for i in range(3):
        client.post(
            "/api/users",
            data=json.dumps({"name": f"User{i}", "email": f"user{i}@example.com"}),
            content_type="application/json",
        )
    resp = client.get("/api/users?page=1&per_page=2")
    data = resp.get_json()
    assert data["status"] == "success"
    assert len(data["data"]) <= 2
    assert "meta" in data


def test_create_product(client):
    resp = client.post(
        "/api/products",
        data=json.dumps({"name": "Widget", "price": 9.99}),
        content_type="application/json",
    )
    assert resp.status_code == 201
    assert resp.get_json()["data"]["price"] == 9.99


def test_create_order(client):
    # create user first
    user_resp = client.post(
        "/api/users",
        data=json.dumps({"name": "Bob", "email": "bob@example.com"}),
        content_type="application/json",
    )
    user_id = user_resp.get_json()["data"]["id"]

    resp = client.post(
        "/api/orders",
        data=json.dumps({
            "user_id": user_id,
            "total": 49.99,
            "shipping_address": "123 Main St",
        }),
        content_type="application/json",
    )
    assert resp.status_code == 201
    assert resp.get_json()["data"]["status"] == "pending"


def test_validation_errors(client):
    resp = client.post(
        "/api/users",
        data=json.dumps({"name": ""}),
        content_type="application/json",
    )
    assert resp.status_code == 400
    body = resp.get_json()
    assert body["code"] == "VALIDATION_ERROR"


def test_not_found(client):
    resp = client.get("/api/users/99999")
    assert resp.status_code == 404
    assert resp.get_json()["code"] == "NOT_FOUND"


def test_delete_user(client):
    resp = client.post(
        "/api/users",
        data=json.dumps({"name": "ToDelete", "email": "del@example.com"}),
        content_type="application/json",
    )
    uid = resp.get_json()["data"]["id"]
    resp = client.delete(f"/api/users/{uid}")
    assert resp.status_code == 200

    resp = client.get(f"/api/users/{uid}")
    assert resp.status_code == 404
