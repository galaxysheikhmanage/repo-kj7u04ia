from src.models.order import Order, ORDER_FIELDS
from src.utils import get_db, serialize_model


def get_order_by_id(order_id):
    with get_db() as db:
        order = db.query(Order).filter(Order.id == order_id).first()
        return serialize_model(order, ORDER_FIELDS) if order else None


def get_orders_by_user(user_id):
    with get_db() as db:
        orders = db.query(Order).filter(Order.user_id == user_id).all()
        return [serialize_model(o, ORDER_FIELDS) for o in orders]


def search_orders(user_id=None, status=None, min_total=None, max_total=None):
    with get_db() as db:
        query = db.query(Order)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        if min_total is not None:
            query = query.filter(Order.total >= min_total)
        if max_total is not None:
            query = query.filter(Order.total <= max_total)
        return [serialize_model(o, ORDER_FIELDS) for o in query.all()]
