from flask import request

DEFAULT_PAGE = 1
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100


def paginate(query):
    """Apply pagination to a SQLAlchemy query using request args.

    Returns (items, page, per_page, total).
    """
    page = request.args.get("page", DEFAULT_PAGE, type=int)
    per_page = request.args.get("per_page", DEFAULT_PER_PAGE, type=int)
    page = max(1, page)
    per_page = max(1, min(per_page, MAX_PER_PAGE))

    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return items, page, per_page, total
