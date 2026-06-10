from src.models.product import Product, PRODUCT_FIELDS
from src.utils import get_db, serialize_model


def get_product_by_id(product_id):
    with get_db() as db:
        product = db.query(Product).filter(Product.id == product_id).first()
        return serialize_model(product, PRODUCT_FIELDS) if product else None


def search_products(name=None, category=None, min_price=None, max_price=None):
    with get_db() as db:
        query = db.query(Product)
        if name:
            query = query.filter(Product.name.ilike(f"%{name}%"))
        if category:
            query = query.filter(Product.category == category)
        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        return [serialize_model(p, PRODUCT_FIELDS) for p in query.all()]
