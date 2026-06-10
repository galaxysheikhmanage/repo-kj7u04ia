import logging
import time
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.user import User

logger = logging.getLogger(__name__)
users_bp = Blueprint("users", __name__)


@users_bp.route("/users", methods=["GET"])
def list_users():
    start_time = time.time()
    logger.info("Received request: GET /users")
    db = SessionLocal()
    try:
        # --- pagination (duplicated in every list endpoint) ---
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        if page < 1:
            page = 1
        if per_page < 1:
            per_page = 1
        if per_page > 100:
            per_page = 100

        query = db.query(User)

        # --- filtering ---
        if request.args.get("name"):
            query = query.filter(User.name.ilike(f"%{request.args.get('name')}%"))
        if request.args.get("email"):
            query = query.filter(User.email.ilike(f"%{request.args.get('email')}%"))

        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        # --- serialize (duplicated pattern) ---
        result = []
        for user in items:
            result.append({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None,
            })

        elapsed = time.time() - start_time
        logger.info(f"Request GET /users completed in {elapsed:.3f}s")

        # --- response envelope (duplicated everywhere) ---
        return jsonify({
            "status": "success",
            "data": result,
            "meta": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
            },
        }), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in GET /users: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /users: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@users_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    start_time = time.time()
    logger.info(f"Received request: GET /users/{user_id}")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return jsonify({"status": "error", "message": "User not found", "code": "NOT_FOUND"}), 404

        result = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request GET /users/{user_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in GET /users/{user_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /users/{user_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@users_bp.route("/users", methods=["POST"])
def create_user():
    start_time = time.time()
    logger.info("Received request: POST /users")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        # --- validation (duplicated pattern) ---
        errors = []
        if not data.get("name"):
            errors.append({"field": "name", "message": "Name is required"})
        elif len(data["name"]) > 100:
            errors.append({"field": "name", "message": "Name must be at most 100 characters"})

        if not data.get("email"):
            errors.append({"field": "email", "message": "Email is required"})
        elif "@" not in data["email"]:
            errors.append({"field": "email", "message": "Invalid email format"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

        # --- check for duplicates ---
        existing = db.query(User).filter(User.email == data["email"]).first()
        if existing:
            return jsonify({"status": "error", "message": "Email already in use", "code": "DUPLICATE_ERROR"}), 409

        user = User(
            name=data["name"],
            email=data["email"],
            role=data.get("role", "customer"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        result = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request POST /users completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 201
    except SQLAlchemyError as e:
        logger.error(f"Database error in POST /users: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in POST /users: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@users_bp.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    start_time = time.time()
    logger.info(f"Received request: PUT /users/{user_id}")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return jsonify({"status": "error", "message": "User not found", "code": "NOT_FOUND"}), 404

        # --- validation (same pattern again) ---
        errors = []
        if "name" in data and not data["name"]:
            errors.append({"field": "name", "message": "Name cannot be empty"})
        elif "name" in data and len(data["name"]) > 100:
            errors.append({"field": "name", "message": "Name must be at most 100 characters"})

        if "email" in data and not data["email"]:
            errors.append({"field": "email", "message": "Email cannot be empty"})
        elif "email" in data and "@" not in data["email"]:
            errors.append({"field": "email", "message": "Invalid email format"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

        if "name" in data:
            user.name = data["name"]
        if "email" in data:
            user.email = data["email"]
        if "role" in data:
            user.role = data["role"]
        user.updated_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(user)

        result = {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request PUT /users/{user_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in PUT /users/{user_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in PUT /users/{user_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@users_bp.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    start_time = time.time()
    logger.info(f"Received request: DELETE /users/{user_id}")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return jsonify({"status": "error", "message": "User not found", "code": "NOT_FOUND"}), 404

        db.delete(user)
        db.commit()

        elapsed = time.time() - start_time
        logger.info(f"Request DELETE /users/{user_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "message": "User deleted"}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in DELETE /users/{user_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in DELETE /users/{user_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()
