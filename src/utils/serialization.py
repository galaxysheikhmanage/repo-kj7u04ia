from datetime import datetime


def serialize_model(instance, fields):
    """Serialize a SQLAlchemy model instance to a dict.

    ``fields`` is a list of attribute names. ``datetime`` values are
    converted via ``.isoformat()``; ``None`` values pass through.
    """
    result = {}
    for field in fields:
        value = getattr(instance, field)
        if isinstance(value, datetime):
            value = value.isoformat()
        result[field] = value
    return result
