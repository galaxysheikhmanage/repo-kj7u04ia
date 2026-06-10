from datetime import datetime, timezone
from flask import Blueprint, request
from src.models.user import User, USER_FIELDS
from src.utils import (
    get_db,
    handle_errors,
    paginate,
    serialize_model,
    success_response,
    success_list_response,
    error_response,
    ValidationCollector,
)

users_bp = Blueprint("users", __name__)


@users_bp.route("/users", methods=["GET"])
@handle_errors
def list_users():
    with get_db() as db:
        query = db.query(User)
        if request.args.get("name"):
            query = query.filter(User.name.ilike(f"%{request.args['name']}%"))
        if request.args.get("email"):
            query = query.filter(User.email.ilike(f"%{request.args['email']}%"))

        items, page, per_page, total = paginate(query)
        data = [serialize_model(u, USER_FIELDS) for u in items]
        return success_list_response(data, page, per_page, total)


@users_bp.route("/users/<int:user_id>", methods=["GET"])
@handle_errors
def get_user(user_id):
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return error_response("User not found", "NOT_FOUND", 404)
        return success_response(serialize_model(user, USER_FIELDS))


@users_bp.route("/users", methods=["POST"])
@handle_errors
def create_user():
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if not data.get("name"):
        v.add("name", "Name is required")
    elif len(data["name"]) > 100:
        v.add("name", "Name must be at most 100 characters")
    if not data.get("email"):
        v.add("email", "Email is required")
    elif "@" not in data["email"]:
        v.add("email", "Invalid email format")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        if db.query(User).filter(User.email == data["email"]).first():
            return error_response("Email already in use", "DUPLICATE_ERROR", 409)

        user = User(name=data["name"], email=data["email"], role=data.get("role", "customer"))
        db.add(user)
        db.commit()
        db.refresh(user)
        return success_response(serialize_model(user, USER_FIELDS), 201)


@users_bp.route("/users/<int:user_id>", methods=["PUT"])
@handle_errors
def update_user(user_id):
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if "name" in data and not data["name"]:
        v.add("name", "Name cannot be empty")
    elif "name" in data and len(data["name"]) > 100:
        v.add("name", "Name must be at most 100 characters")
    if "email" in data and not data["email"]:
        v.add("email", "Email cannot be empty")
    elif "email" in data and "@" not in data["email"]:
        v.add("email", "Invalid email format")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return error_response("User not found", "NOT_FOUND", 404)

        if "name" in data:
            user.name = data["name"]
        if "email" in data:
            user.email = data["email"]
        if "role" in data:
            user.role = data["role"]
        user.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(user)
        return success_response(serialize_model(user, USER_FIELDS))


@users_bp.route("/users/<int:user_id>", methods=["DELETE"])
@handle_errors
def delete_user(user_id):
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return error_response("User not found", "NOT_FOUND", 404)
        db.delete(user)
        db.commit()
        return success_response({"message": "User deleted"})
