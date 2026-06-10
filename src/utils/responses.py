from flask import jsonify


def success_response(data, status_code=200):
    """Return a standard success envelope."""
    return jsonify({"status": "success", "data": data}), status_code


def success_list_response(data, page, per_page, total):
    """Return a paginated success envelope."""
    return jsonify({
        "status": "success",
        "data": data,
        "meta": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
        },
    }), 200


def error_response(message, code, status_code, errors=None):
    """Return a standard error envelope."""
    body = {"status": "error", "message": message, "code": code}
    if errors:
        body["errors"] = errors
    return jsonify(body), status_code
