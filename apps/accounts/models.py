from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.accounts.managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """Single-role Super Admin user account for UMS."""

    ROLE_SUPER_ADMIN = "SUPER_ADMIN"
    ROLE_CHOICES = [
        (ROLE_SUPER_ADMIN, "Super Admin"),
    ]

    email = models.EmailField(unique=True, max_length=255)
    username = models.CharField(unique=True, max_length=150)
    full_name = models.CharField(max_length=255, default="Super Admin")
    role = models.CharField(max_length=32, choices=ROLE_CHOICES, default=ROLE_SUPER_ADMIN)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "full_name"]

    class Meta:
        db_table = "ums_users"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.email})"

    @property
    def role_display(self) -> str:
        return self.get_role_display()
