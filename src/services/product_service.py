import logging
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.product import Product

logger = logging.getLogger(__name__)


def get_product_by_id(product_id):
    db = SessionLocal()
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            return None
        return {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock": product.stock,
            "category": product.category,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
        }
    except SQLAlchemyError as e:
        logger.error(f"Database error fetching product {product_id}: {str(e)}")
        raise
    finally:
        db.close()


def search_products(name=None, category=None, min_price=None, max_price=None):
    db = SessionLocal()
    try:
        query = db.query(Product)
        if name:
            query = query.filter(Product.name.ilike(f"%{name}%"))
        if category:
            query = query.filter(Product.category == category)
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        products = query.all()
        result = []
        for product in products:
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
        return result
    except SQLAlchemyError as e:
        logger.error(f"Database error searching products: {str(e)}")
        raise
    finally:
        db.close()
