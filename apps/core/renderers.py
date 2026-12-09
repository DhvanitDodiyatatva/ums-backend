from rest_framework.renderers import JSONRenderer


class UmsJSONRenderer(JSONRenderer):
    """Wrap DRF responses in the standard UMS API envelope."""

    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = renderer_context.get("response") if renderer_context else None
        status_code = response.status_code if response is not None else 200

        if status_code == 204:
            return b""

        if isinstance(data, dict) and {"success", "status_code", "errors"}.issubset(data.keys()):
            return super().render(data, accepted_media_type, renderer_context)

        is_success = 200 <= status_code < 400
        message = "Success" if is_success else "Error"
        errors = []
        payload = data

        if isinstance(data, dict) and "message" in data and len(data) > 1 and "results" not in data:
            message = data.get("message", message)

        if not is_success:
            errors = [data] if data is not None else []
            payload = None

        envelope = {
            "message": message,
            "success": is_success,
            "errors": errors,
            "status_code": status_code,
            "data": payload,
        }
        return super().render(envelope, accepted_media_type, renderer_context)
