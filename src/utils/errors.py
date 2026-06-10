import logging
import time
import functools
from flask import request as flask_request
from sqlalchemy.exc import SQLAlchemyError
from src.utils.responses import error_response

logger = logging.getLogger(__name__)


def handle_errors(fn):
    """Decorator that wraps a route handler with:

    * request logging and timing
    * SQLAlchemy error → 500 JSON response
    * generic exception  → 500 JSON response
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        endpoint = f"{flask_request.method} {flask_request.path}"
        logger.info("Received request: %s", endpoint)
        try:
            result = fn(*args, **kwargs)
            elapsed = time.time() - start_time
            logger.info("Request %s completed in %.3fs", endpoint, elapsed)
            return result
        except SQLAlchemyError as exc:
            logger.error("Database error in %s: %s", endpoint, exc)
            return error_response("Database error occurred", "DB_ERROR", 500)
        except Exception as exc:
            logger.error("Unexpected error in %s: %s", endpoint, exc)
            return error_response("Internal server error", "INTERNAL_ERROR", 500)

    return wrapper
