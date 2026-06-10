import logging
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError
from src.models.database import SessionLocal
from src.models.user import User

logger = logging.getLogger(__name__)


def get_user_by_id(user_id):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }
    except SQLAlchemyError as e:
        logger.error(f"Database error fetching user {user_id}: {str(e)}")
        raise
    finally:
        db.close()


def get_user_by_email(email):
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return None
        return {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }
    except SQLAlchemyError as e:
        logger.error(f"Database error fetching user by email {email}: {str(e)}")
        raise
    finally:
        db.close()


def search_users(name=None, email=None, role=None):
    db = SessionLocal()
    try:
        query = db.query(User)
        if name:
            query = query.filter(User.name.ilike(f"%{name}%"))
        if email:
            query = query.filter(User.email.ilike(f"%{email}%"))
        if role:
            query = query.filter(User.role == role)
        users = query.all()
        result = []
        for user in users:
            result.append({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None,
            })
        return result
    except SQLAlchemyError as e:
        logger.error(f"Database error searching users: {str(e)}")
        raise
    finally:
        db.close()
