from rest_framework import status
from rest_framework.views import exception_handler


def _flatten_errors(detail) -> list:
    if isinstance(detail, list):
        return detail
    if isinstance(detail, dict):
        items = []
        for field, err in detail.items():
            items.append({"field": field, "detail": err})
        return items
    return [{"detail": str(detail)}]


def ums_exception_handler(exc, context):
    """Return consistent UMS error envelopes for DRF exceptions."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    message = "Validation failed" if response.status_code == status.HTTP_400_BAD_REQUEST else "Request failed"
    if isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])

    response.data = {
        "message": message,
        "success": False,
        "errors": _flatten_errors(response.data),
        "status_code": response.status_code,
        "data": None,
    }
    return response
