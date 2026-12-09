import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()


class Command(BaseCommand):
    """Create or verify the default Super Admin account from environment variables."""

    help = "Create the default Super Admin account if it does not exist."

    def handle(self, *args, **options):
        email = os.getenv("DEFAULT_SUPERADMIN_EMAIL", "admin@ums.local")
        username = os.getenv("DEFAULT_SUPERADMIN_USERNAME", "superadmin")
        full_name = os.getenv("DEFAULT_SUPERADMIN_NAME", "Super Admin")
        password = os.getenv("DEFAULT_SUPERADMIN_PASSWORD", "Admin@12345")

        existing = User.objects.filter(email=email).first()
        if existing:
            self.stdout.write(self.style.WARNING(f"Super Admin '{email}' already exists."))
            return

        User.objects.create_superuser(
            email=email,
            username=username,
            full_name=full_name,
            password=password,
        )
        self.stdout.write(self.style.SUCCESS(f"Created Super Admin '{email}' (username: '{username}')."))
