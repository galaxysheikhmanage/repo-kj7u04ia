import logging
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.order import Order

logger = logging.getLogger(__name__)


def get_order_by_id(order_id):
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            return None
        return {
            "id": order.id,
            "user_id": order.user_id,
            "total": order.total,
            "status": order.status,
            "shipping_address": order.shipping_address,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "updated_at": order.updated_at.isoformat() if order.updated_at else None,
        }
    except SQLAlchemyError as e:
        logger.error(f"Database error fetching order {order_id}: {str(e)}")
        raise
    finally:
        db.close()


def get_orders_by_user(user_id):
    db = SessionLocal()
    try:
        orders = db.query(Order).filter(Order.user_id == user_id).all()
        result = []
        for order in orders:
            result.append({
                "id": order.id,
                "user_id": order.user_id,
                "total": order.total,
                "status": order.status,
                "shipping_address": order.shipping_address,
                "created_at": order.created_at.isoformat() if order.created_at else None,
                "updated_at": order.updated_at.isoformat() if order.updated_at else None,
            })
        return result
    except SQLAlchemyError as e:
        logger.error(f"Database error fetching orders for user {user_id}: {str(e)}")
        raise
    finally:
        db.close()


def search_orders(user_id=None, status=None, min_total=None, max_total=None):
    db = SessionLocal()
    try:
        query = db.query(Order)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        if status:
            query = query.filter(Order.status == status)
        if min_total is not None:
            query = query.filter(Order.total >= min_total)
        if max_total is not None:
            query = query.filter(Order.total <= max_total)
        orders = query.all()
        result = []
        for order in orders:
            result.append({
                "id": order.id,
                "user_id": order.user_id,
                "total": order.total,
                "status": order.status,
                "shipping_address": order.shipping_address,
                "created_at": order.created_at.isoformat() if order.created_at else None,
                "updated_at": order.updated_at.isoformat() if order.updated_at else None,
            })
        return result
    except SQLAlchemyError as e:
        logger.error(f"Database error searching orders: {str(e)}")
        raise
    finally:
        db.close()
