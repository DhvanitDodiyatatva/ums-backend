from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel


class AcademicYear(TimeStampedSoftDeleteModel):
    """Academic Year master (e.g., 2024-25) with start and end dates."""

    name = models.CharField(max_length=150, db_index=True)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        db_table = "ums_academic_years"
        ordering = ["-start_date", "name"]

    def __str__(self) -> str:
        return self.name
