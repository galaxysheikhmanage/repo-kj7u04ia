import logging
import time
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.order import Order

logger = logging.getLogger(__name__)
orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders", methods=["GET"])
def list_orders():
    start_time = time.time()
    logger.info("Received request: GET /orders")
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

        query = db.query(Order)

        # --- filtering ---
        if request.args.get("user_id"):
            query = query.filter(Order.user_id == int(request.args.get("user_id")))
        if request.args.get("status"):
            query = query.filter(Order.status == request.args.get("status"))

        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        # --- serialize (duplicated pattern) ---
        result = []
        for order in items:
            result.append({
                "id": order.id,
                "user_id": order.user_id,
                "total": order.total,
                "status": order.status,
                "shipping_address": order.shipping_address,
                "created_at": order.created_at.isoformat() if order.created_at else None,
                "updated_at": order.updated_at.isoformat() if order.updated_at else None,
            })

        elapsed = time.time() - start_time
        logger.info(f"Request GET /orders completed in {elapsed:.3f}s")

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
        logger.error(f"Database error in GET /orders: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /orders: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    start_time = time.time()
    logger.info(f"Received request: GET /orders/{order_id}")
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return jsonify({"status": "error", "message": "Order not found", "code": "NOT_FOUND"}), 404

        result = {
            "id": order.id,
            "user_id": order.user_id,
            "total": order.total,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request GET /orders/{order_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in GET /orders/{order_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /orders/{order_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@orders_bp.route("/orders", methods=["POST"])
def create_order():
    start_time = time.time()
    logger.info("Received request: POST /orders")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        # --- validation (duplicated pattern) ---
        errors = []
        if data.get("user_id") is None:
            errors.append({"field": "user_id", "message": "User ID is required"})
        elif not isinstance(data["user_id"], int):
            errors.append({"field": "user_id", "message": "User ID must be an integer"})

        if data.get("total") is None:
            errors.append({"field": "total", "message": "Total is required"})
        elif not isinstance(data["total"], (int, float)) or data["total"] < 0:
            errors.append({"field": "total", "message": "Total must be a non-negative number"})

        if not data.get("shipping_address"):
            errors.append({"field": "shipping_address", "message": "Shipping address is required"})
        elif len(data["shipping_address"]) > 500:
            errors.append({"field": "shipping_address", "message": "Shipping address must be at most 500 characters"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

        order = Order(
            user_id=data["user_id"],
            total=data["total"],
            status=data.get("status", "pending"),
            shipping_address=data["shipping_address"],
        )
        db.add(order)
        db.commit()
        db.refresh(order)

        result = {
            "id": order.id,
            "user_id": order.user_id,
            "total": order.total,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request POST /orders completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 201
    except SQLAlchemyError as e:
        logger.error(f"Database error in POST /orders: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in POST /orders: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@orders_bp.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    start_time = time.time()
    logger.info(f"Received request: PUT /orders/{order_id}")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return jsonify({"status": "error", "message": "Order not found", "code": "NOT_FOUND"}), 404

        # --- validation (same pattern again) ---
        errors = []
        if "total" in data:
            if not isinstance(data["total"], (int, float)) or data["total"] < 0:
                errors.append({"field": "total", "message": "Total must be a non-negative number"})

        if "status" in data:
            valid_statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
            if data["status"] not in valid_statuses:
                errors.append({"field": "status", "message": f"Status must be one of: {', '.join(valid_statuses)}"})

        if "shipping_address" in data and len(data["shipping_address"]) > 500:
            errors.append({"field": "shipping_address", "message": "Shipping address must be at most 500 characters"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

        if "total" in data:
            order.total = data["total"]
        if "status" in data:
            order.status = data["status"]
        if "shipping_address" in data:
            order.shipping_address = data["shipping_address"]
        order.updated_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(order)

        result = {
            "id": order.id,
            "user_id": order.user_id,
            "total": order.total,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request PUT /orders/{order_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in PUT /orders/{order_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in PUT /orders/{order_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@orders_bp.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    start_time = time.time()
    logger.info(f"Received request: DELETE /orders/{order_id}")
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return jsonify({"status": "error", "message": "Order not found", "code": "NOT_FOUND"}), 404

        db.delete(order)
        db.commit()

        elapsed = time.time() - start_time
        logger.info(f"Request DELETE /orders/{order_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "message": "Order deleted"}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in DELETE /orders/{order_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in DELETE /orders/{order_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()
