from datetime import datetime, timezone
from flask import Blueprint, request
from src.models.order import Order, ORDER_FIELDS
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

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/orders", methods=["GET"])
@handle_errors
def list_orders():
    with get_db() as db:
        query = db.query(Order)
        if request.args.get("user_id"):
            query = query.filter(Order.user_id == int(request.args["user_id"]))
        if request.args.get("status"):
            query = query.filter(Order.status == request.args["status"])

        items, page, per_page, total = paginate(query)
        data = [serialize_model(o, ORDER_FIELDS) for o in items]
        return success_list_response(data, page, per_page, total)


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
@handle_errors
def get_order(order_id):
    with get_db() as db:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return error_response("Order not found", "NOT_FOUND", 404)
        return success_response(serialize_model(order, ORDER_FIELDS))


@orders_bp.route("/orders", methods=["POST"])
@handle_errors
def create_order():
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if data.get("user_id") is None:
        v.add("user_id", "User ID is required")
    elif not isinstance(data["user_id"], int):
        v.add("user_id", "User ID must be an integer")
    if data.get("total") is None:
        v.add("total", "Total is required")
    elif not isinstance(data["total"], (int, float)) or data["total"] < 0:
        v.add("total", "Total must be a non-negative number")
    if not data.get("shipping_address"):
        v.add("shipping_address", "Shipping address is required")
    elif len(data["shipping_address"]) > 500:
        v.add("shipping_address", "Shipping address must be at most 500 characters")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        order = Order(
            user_id=data["user_id"],
            total=data["total"],
            status=data.get("status", "pending"),
            shipping_address=data["shipping_address"],
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        return success_response(serialize_model(order, ORDER_FIELDS), 201)


@orders_bp.route("/orders/<int:order_id>", methods=["PUT"])
@handle_errors
def update_order(order_id):
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if "total" in data:
        if not isinstance(data["total"], (int, float)) or data["total"] < 0:
            v.add("total", "Total must be a non-negative number")
    if "status" in data:
        valid_statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
        if data["status"] not in valid_statuses:
            v.add("status", f"Status must be one of: {', '.join(valid_statuses)}")
    if "shipping_address" in data and len(data["shipping_address"]) > 500:
        v.add("shipping_address", "Shipping address must be at most 500 characters")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return error_response("Order not found", "NOT_FOUND", 404)

        if "total" in data:
            order.total = data["total"]
        if "status" in data:
            order.status = data["status"]
        if "shipping_address" in data:
            order.shipping_address = data["shipping_address"]
        order.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(order)
        return success_response(serialize_model(order, ORDER_FIELDS))


@orders_bp.route("/orders/<int:order_id>", methods=["DELETE"])
@handle_errors
def delete_order(order_id):
    with get_db() as db:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return error_response("Order not found", "NOT_FOUND", 404)
        db.delete(order)
        db.commit()
        return success_response({"message": "Order deleted"})
