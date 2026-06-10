from contextlib import contextmanager
from src.models.database import SessionLocal


@contextmanager
def get_db():
    """Yield a SQLAlchemy session that auto-closes and rolls back on error."""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
