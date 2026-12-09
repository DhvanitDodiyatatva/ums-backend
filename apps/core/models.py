from django.conf import settings
from django.db import models
from django.utils import timezone


class ActiveManager(models.Manager):
    """Default manager that excludes soft-deleted records."""

    def get_queryset(self) -> models.QuerySet:
        return super().get_queryset().filter(is_deleted=False)


class TimeStampedSoftDeleteModel(models.Model):
    """Abstract base model providing approval status, soft delete, and audit fields."""

    is_approved = models.BooleanField(default=True, db_index=True)
    is_deleted = models.BooleanField(default=False, db_index=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_updated",
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(app_label)s_%(class)s_approved",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ActiveManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def soft_delete(self, user=None) -> None:
        """Mark the record as deleted without removing the row from MySQL."""
        self.is_deleted = True
        if user is not None and getattr(user, "is_authenticated", False):
            self.updated_by = user
        self.save(update_fields=["is_deleted", "updated_by", "updated_at"])

    def save(self, *args, **kwargs) -> None:
        if self.is_approved and self.approval_date is None:
            self.approval_date = timezone.now()
        super().save(*args, **kwargs)
