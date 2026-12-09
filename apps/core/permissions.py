from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """Allow access only to authenticated active Super Admin users."""

    message = "Authentication with Super Admin role is required."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        return getattr(user, "role", None) == "SUPER_ADMIN" or user.is_superuser
