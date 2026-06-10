import logging
import time
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.product import Product

logger = logging.getLogger(__name__)
products_bp = Blueprint("products", __name__)


@products_bp.route("/products", methods=["GET"])
def list_products():
    start_time = time.time()
    logger.info("Received request: GET /products")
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

        query = db.query(Product)

        # --- filtering ---
        if request.args.get("name"):
            query = query.filter(Product.name.ilike(f"%{request.args.get('name')}%"))
        if request.args.get("category"):
            query = query.filter(Product.category == request.args.get("category"))
        if request.args.get("min_price"):
            query = query.filter(Product.price >= float(request.args.get("min_price")))
        if request.args.get("max_price"):
            query = query.filter(Product.price <= float(request.args.get("max_price")))

        total = query.count()
        items = query.offset((page - 1) * per_page).limit(per_page).all()

        # --- serialize (duplicated pattern) ---
        result = []
        for product in items:
            result.append({
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "stock": product.stock,
                "category": product.category,
                "created_at": product.created_at.isoformat() if product.created_at else None,
                "updated_at": product.updated_at.isoformat() if product.updated_at else None,
            })

        elapsed = time.time() - start_time
        logger.info(f"Request GET /products completed in {elapsed:.3f}s")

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
        logger.error(f"Database error in GET /products: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /products: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    start_time = time.time()
    logger.info(f"Received request: GET /products/{product_id}")
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return jsonify({"status": "error", "message": "Product not found", "code": "NOT_FOUND"}), 404

        result = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "category": product.category,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request GET /products/{product_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in GET /products/{product_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in GET /products/{product_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@products_bp.route("/products", methods=["POST"])
def create_product():
    start_time = time.time()
    logger.info("Received request: POST /products")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        # --- validation (duplicated pattern) ---
        errors = []
        if not data.get("name"):
            errors.append({"field": "name", "message": "Name is required"})
        elif len(data["name"]) > 200:
            errors.append({"field": "name", "message": "Name must be at most 200 characters"})

        if data.get("price") is None:
            errors.append({"field": "price", "message": "Price is required"})
        elif not isinstance(data["price"], (int, float)) or data["price"] < 0:
            errors.append({"field": "price", "message": "Price must be a non-negative number"})

        if data.get("stock") is not None:
            if not isinstance(data["stock"], int) or data["stock"] < 0:
                errors.append({"field": "stock", "message": "Stock must be a non-negative integer"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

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

        result = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "category": product.category,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request POST /products completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 201
    except SQLAlchemyError as e:
        logger.error(f"Database error in POST /products: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in POST /products: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    start_time = time.time()
    logger.info(f"Received request: PUT /products/{product_id}")
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"status": "error", "message": "Request body is required", "code": "VALIDATION_ERROR"}), 400

        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return jsonify({"status": "error", "message": "Product not found", "code": "NOT_FOUND"}), 404

        # --- validation (same pattern again) ---
        errors = []
        if "name" in data and not data["name"]:
            errors.append({"field": "name", "message": "Name cannot be empty"})
        elif "name" in data and len(data["name"]) > 200:
            errors.append({"field": "name", "message": "Name must be at most 200 characters"})

        if "price" in data:
            if not isinstance(data["price"], (int, float)) or data["price"] < 0:
                errors.append({"field": "price", "message": "Price must be a non-negative number"})

        if "stock" in data:
            if not isinstance(data["stock"], int) or data["stock"] < 0:
                errors.append({"field": "stock", "message": "Stock must be a non-negative integer"})

        if errors:
            return jsonify({"status": "error", "message": "Validation failed", "code": "VALIDATION_ERROR", "errors": errors}), 400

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

        result = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "category": product.category,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }

        elapsed = time.time() - start_time
        logger.info(f"Request PUT /products/{product_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "data": result}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in PUT /products/{product_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in PUT /products/{product_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()


@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    start_time = time.time()
    logger.info(f"Received request: DELETE /products/{product_id}")
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return jsonify({"status": "error", "message": "Product not found", "code": "NOT_FOUND"}), 404

        db.delete(product)
        db.commit()

        elapsed = time.time() - start_time
        logger.info(f"Request DELETE /products/{product_id} completed in {elapsed:.3f}s")

        return jsonify({"status": "success", "message": "Product deleted"}), 200
    except SQLAlchemyError as e:
        logger.error(f"Database error in DELETE /products/{product_id}: {str(e)}")
        db.rollback()
        return jsonify({"status": "error", "message": "Database error occurred", "code": "DB_ERROR"}), 500
    except Exception as e:
        logger.error(f"Unexpected error in DELETE /products/{product_id}: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error", "code": "INTERNAL_ERROR"}), 500
    finally:
        db.close()
