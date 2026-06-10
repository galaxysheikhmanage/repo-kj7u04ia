from src.utils.responses import error_response


class ValidationCollector:
    """Collect field-level validation errors, then flush them as a response."""

    def __init__(self):
        self._errors = []

    def add(self, field, message):
        self._errors.append({"field": field, "message": message})

    @property
    def has_errors(self):
        return bool(self._errors)

    def response(self):
        """Return a 400 validation error response."""
        return error_response(
            "Validation failed", "VALIDATION_ERROR", 400, errors=self._errors
        )


def validate_required(data, field, label=None):
    """Return an error dict if ``data[field]`` is missing or empty, else None."""
    label = label or field.replace("_", " ").title()
    if not data.get(field):
        return {"field": field, "message": f"{label} is required"}
    return None


def validate_max_length(data, field, max_len, label=None):
    """Return an error dict if ``data[field]`` exceeds *max_len*, else None."""
    label = label or field.replace("_", " ").title()
    value = data.get(field)
    if value and len(value) > max_len:
        return {"field": field, "message": f"{label} must be at most {max_len} characters"}
    return None


def validate_email(data, field="email"):
    """Return an error dict if ``data[field]`` is not a valid email, else None."""
    value = data.get(field, "")
    if value and "@" not in value:
        return {"field": field, "message": "Invalid email format"}
    return None
