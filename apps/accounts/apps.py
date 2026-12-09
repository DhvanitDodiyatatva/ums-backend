from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Configuration for single-role Super Admin authentication app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
