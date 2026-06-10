from datetime import datetime, timezone
from flask import Blueprint, request
from src.models.product import Product, PRODUCT_FIELDS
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

products_bp = Blueprint("products", __name__)


@products_bp.route("/products", methods=["GET"])
@handle_errors
def list_products():
    with get_db() as db:
        query = db.query(Product)
        if request.args.get("name"):
            query = query.filter(Product.name.ilike(f"%{request.args['name']}%"))
        if request.args.get("category"):
            query = query.filter(Product.category == request.args["category"])
        if request.args.get("min_price"):
            query = query.filter(Product.price >= float(request.args["min_price"]))
        if request.args.get("max_price"):
            query = query.filter(Product.price <= float(request.args["max_price"]))

        items, page, per_page, total = paginate(query)
        data = [serialize_model(p, PRODUCT_FIELDS) for p in items]
        return success_list_response(data, page, per_page, total)


@products_bp.route("/products/<int:product_id>", methods=["GET"])
@handle_errors
def get_product(product_id):
    with get_db() as db:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return error_response("Product not found", "NOT_FOUND", 404)
        return success_response(serialize_model(product, PRODUCT_FIELDS))


@products_bp.route("/products", methods=["POST"])
@handle_errors
def create_product():
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if not data.get("name"):
        v.add("name", "Name is required")
    elif len(data["name"]) > 200:
        v.add("name", "Name must be at most 200 characters")
    if data.get("price") is None:
        v.add("price", "Price is required")
    elif not isinstance(data["price"], (int, float)) or data["price"] < 0:
        v.add("price", "Price must be a non-negative number")
    if data.get("stock") is not None:
        if not isinstance(data["stock"], int) or data["stock"] < 0:
            v.add("stock", "Stock must be a non-negative integer")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        product = Product(
            name=data["name"],
            description=data.get("description", ""),
            price=data["price"],
            stock=data.get("stock", 0),
            category=data.get("category"),
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        return success_response(serialize_model(product, PRODUCT_FIELDS), 201)


@products_bp.route("/products/<int:product_id>", methods=["PUT"])
@handle_errors
def update_product(product_id):
    data = request.get_json()
    if not data:
        return error_response("Request body is required", "VALIDATION_ERROR", 400)

    v = ValidationCollector()
    if "name" in data and not data["name"]:
        v.add("name", "Name cannot be empty")
    elif "name" in data and len(data["name"]) > 200:
        v.add("name", "Name must be at most 200 characters")
    if "price" in data:
        if not isinstance(data["price"], (int, float)) or data["price"] < 0:
            v.add("price", "Price must be a non-negative number")
    if "stock" in data:
        if not isinstance(data["stock"], int) or data["stock"] < 0:
            v.add("stock", "Stock must be a non-negative integer")
    if v.has_errors:
        return v.response()

    with get_db() as db:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return error_response("Product not found", "NOT_FOUND", 404)

        if "name" in data:
            product.name = data["name"]
        if "description" in data:
            product.description = data["description"]
        if "price" in data:
            product.price = data["price"]
        if "stock" in data:
            product.stock = data["stock"]
        if "category" in data:
            product.category = data["category"]
        product.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(product)
        return success_response(serialize_model(product, PRODUCT_FIELDS))


@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
@handle_errors
def delete_product(product_id):
    with get_db() as db:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return error_response("Product not found", "NOT_FOUND", 404)
        db.delete(product)
        db.commit()
        return success_response({"message": "Product deleted"})
