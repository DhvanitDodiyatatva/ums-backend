from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel
from apps.masters.models import AcademicBatch


class BatchCarryForwardLog(TimeStampedSoftDeleteModel):
    """Audit log capturing each Academic Batch Carry Forward execution."""

    from_academic_batch = models.ForeignKey(
        AcademicBatch,
        on_delete=models.PROTECT,
        related_name="carry_forward_from_logs",
    )
    to_academic_batch = models.ForeignKey(
        AcademicBatch,
        on_delete=models.PROTECT,
        related_name="carry_forward_to_logs",
    )
    is_mapped_course_carried_forward = models.BooleanField(default=False)
    program_ids_json = models.JSONField(default=list)
    programs_carried_count = models.PositiveIntegerField(default=0)
    programs_skipped_count = models.PositiveIntegerField(default=0)
    offerings_carried_count = models.PositiveIntegerField(default=0)
    offerings_skipped_count = models.PositiveIntegerField(default=0)
    executed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="batch_carry_forwards",
    )

    class Meta:
        db_table = "ums_batch_carry_forward_logs"
        ordering = ["-created_at", "-id"]

    def __str__(self) -> str:
        return f"{self.from_academic_batch.name} -> {self.to_academic_batch.name}"
