from src.models.user import User, USER_FIELDS
from src.utils import get_db, serialize_model


def get_user_by_id(user_id):
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        return serialize_model(user, USER_FIELDS) if user else None


def get_user_by_email(email):
    with get_db() as db:
        user = db.query(User).filter(User.email == email).first()
        return serialize_model(user, USER_FIELDS) if user else None


def search_users(name=None, email=None, role=None):
    with get_db() as db:
        query = db.query(User)
        if name:
            query = query.filter(User.name.ilike(f"%{name}%"))
        if email:
            query = query.filter(User.email.ilike(f"%{email}%"))
        if role:
            query = query.filter(User.role == role)
        return [serialize_model(u, USER_FIELDS) for u in query.all()]
