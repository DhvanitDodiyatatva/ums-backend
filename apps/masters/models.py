from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel


class AcademicBatch(TimeStampedSoftDeleteModel):
    """Academic batch (e.g., 2024-25 Batch) used by Carry Forward and Offerings."""

    name = models.CharField(max_length=150, db_index=True)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        db_table = "ums_academic_batches"
        ordering = ["-start_date", "name"]

    def __str__(self) -> str:
        return self.name


class Faculty(TimeStampedSoftDeleteModel):
    """University Faculty (e.g., Faculty of Engineering and Technology)."""

    name = models.CharField(max_length=255, db_index=True)
    code = models.CharField(max_length=50, db_index=True)
    short_name = models.CharField(max_length=100, blank=True, default="")
    degree_code = models.CharField(max_length=50, blank=True, default="")
    degree_sequence_number = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = "ums_faculties"
        ordering = ["name"]
        verbose_name_plural = "Faculties"

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class BoardOfStudies(TimeStampedSoftDeleteModel):
    """Board of Studies (BOS) mapped to a Faculty."""

    name = models.CharField(max_length=255, db_index=True)
    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.PROTECT,
        related_name="bos_list",
    )
    description = models.TextField(blank=True, default="")
    bos_chair = models.CharField(max_length=255, blank=True, default="")
    bos_member = models.TextField(blank=True, default="")

    class Meta:
        db_table = "ums_board_of_studies"
        ordering = ["name"]
        verbose_name = "Board of Studies"
        verbose_name_plural = "Boards of Studies"

    def __str__(self) -> str:
        return self.name


class Department(TimeStampedSoftDeleteModel):
    """Operational / Academic Department."""

    name = models.CharField(max_length=255, db_index=True)
    code = models.CharField(max_length=50, blank=True, default="")
    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="departments",
    )
    is_academic_department = models.BooleanField(default=True)
    is_university = models.BooleanField(default=True)

    class Meta:
        db_table = "ums_departments"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class EligibilityHead(TimeStampedSoftDeleteModel):
    """Eligibility Head used by Qualifying Head Templates and Programs."""

    name = models.CharField(max_length=255, db_index=True)

    class Meta:
        db_table = "ums_eligibility_heads"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class IntakeQuota(TimeStampedSoftDeleteModel):
    """Admission Intake Quota master used when Program quota intake is enabled."""

    name = models.CharField(max_length=150, db_index=True)
    code = models.CharField(max_length=50, blank=True, default="")
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = "ums_intake_quotas"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class InputType(TimeStampedSoftDeleteModel):
    """Input field type driving Qualifying Head form controls (SS, MS, CB, TF, etc.)."""

    name = models.CharField(max_length=150, db_index=True)
    short_code = models.CharField(max_length=20, db_index=True)
    is_multiple_selection = models.BooleanField(default=False)
    is_choice = models.BooleanField(default=False)

    class Meta:
        db_table = "ums_input_types"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.short_code})"
