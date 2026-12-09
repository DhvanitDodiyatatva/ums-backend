from django.apps import AppConfig


class MastersConfig(AppConfig):
    """Configuration for supporting UMS reference master entities."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.masters"
