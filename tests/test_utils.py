from datetime import datetime, timezone
from unittest.mock import MagicMock

from src.utils.serialization import serialize_model
from src.utils.validation import ValidationCollector, validate_required, validate_max_length, validate_email
from src.utils.responses import success_response, error_response, success_list_response
from src.app import create_app


def test_serialize_model_basic():
    obj = MagicMock()
    obj.id = 1
    obj.name = "Alice"
    obj.created_at = datetime(2025, 1, 1, tzinfo=timezone.utc)
    result = serialize_model(obj, ("id", "name", "created_at"))
    assert result == {"id": 1, "name": "Alice", "created_at": "2025-01-01T00:00:00+00:00"}


def test_serialize_model_none_datetime():
    obj = MagicMock()
    obj.id = 2
    obj.created_at = None
    result = serialize_model(obj, ("id", "created_at"))
    assert result == {"id": 2, "created_at": None}


def test_validation_collector_empty():
    v = ValidationCollector()
    assert not v.has_errors


def test_validation_collector_with_errors():
    v = ValidationCollector()
    v.add("name", "Name is required")
    v.add("email", "Email is required")
    assert v.has_errors

    app = create_app()
    with app.app_context():
        resp, status = v.response()
        assert status == 400


def test_validate_required():
    assert validate_required({"name": ""}, "name") is not None
    assert validate_required({"name": "Alice"}, "name") is None
    assert validate_required({}, "name") is not None


def test_validate_max_length():
    assert validate_max_length({"name": "x" * 200}, "name", 100) is not None
    assert validate_max_length({"name": "short"}, "name", 100) is None


def test_validate_email():
    assert validate_email({"email": "bad"}) is not None
    assert validate_email({"email": "a@b.com"}) is None
    assert validate_email({"email": ""}) is None


def test_success_response():
    app = create_app()
    with app.app_context():
        resp, code = success_response({"id": 1})
        assert code == 200
        assert resp.get_json()["status"] == "success"


def test_error_response():
    app = create_app()
    with app.app_context():
        resp, code = error_response("Not found", "NOT_FOUND", 404)
        assert code == 404
        body = resp.get_json()
        assert body["code"] == "NOT_FOUND"


def test_success_list_response():
    app = create_app()
    with app.app_context():
        resp, code = success_list_response([{"id": 1}], page=1, per_page=20, total=1)
        assert code == 200
        body = resp.get_json()
        assert body["meta"]["total"] == 1
        assert body["meta"]["total_pages"] == 1
