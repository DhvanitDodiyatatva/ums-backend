from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Configuration for shared core utilities and base models."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
