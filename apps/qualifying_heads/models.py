from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel
from apps.masters.models import EligibilityHead, InputType


class QualifyingHead(TimeStampedSoftDeleteModel):
    """Qualifying Head field definition used across admission & program templates."""

    name = models.CharField(max_length=255, db_index=True)
    label = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    note_for_students = models.TextField(blank=True, default="")
    input_type = models.ForeignKey(
        InputType,
        on_delete=models.PROTECT,
        related_name="qualifying_heads",
    )
    preference_no = models.PositiveIntegerField(default=1)

    is_compulsory = models.BooleanField(default=False)
    is_considered_in_merit = models.BooleanField(default=False)
    is_document_upload_required = models.BooleanField(default=False)
    is_tie_breaker_evaluation_head = models.BooleanField(default=False)
    tie_breaker_evaluation_no = models.PositiveIntegerField(null=True, blank=True)
    is_example_document = models.BooleanField(default=False)
    example_document = models.FileField(
        upload_to="qualifying_heads/examples/",
        null=True,
        blank=True,
    )
    is_exempted_from_entrance_exam = models.BooleanField(default=False)
    is_template_compulsory = models.BooleanField(default=False)

    visible_head_on_true = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="triggered_on_true_by",
    )
    visible_head_on_false = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="triggered_on_false_by",
    )

    class Meta:
        db_table = "ums_qualifying_heads"
        ordering = ["preference_no", "name"]

    def __str__(self) -> str:
        return self.name


class QualifyingHeadChoice(TimeStampedSoftDeleteModel):
    """Choice option for Single Select (SS) and Multi Select (MS) Qualifying Heads."""

    qualifying_head = models.ForeignKey(
        QualifyingHead,
        on_delete=models.CASCADE,
        related_name="choices",
    )
    name = models.CharField(max_length=255)

    class Meta:
        db_table = "ums_qualifying_head_choices"
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name


class QualifyingHeadTemplate(TimeStampedSoftDeleteModel):
    """Reusable template grouping Qualifying Heads and optional Eligibility Heads."""

    name = models.CharField(max_length=255, db_index=True)
    display_preference_no = models.PositiveIntegerField(default=1)
    is_eligibility_dependent = models.BooleanField(default=False)
    is_employer = models.BooleanField(default=False)
    is_add_more = models.BooleanField(default=False)
    is_template_compulsory = models.BooleanField(default=False)
    is_required_for_merit = models.BooleanField(default=False)

    qualifying_heads = models.ManyToManyField(
        QualifyingHead,
        related_name="templates",
    )
    eligibility_heads = models.ManyToManyField(
        EligibilityHead,
        blank=True,
        related_name="qualifying_head_templates",
    )

    class Meta:
        db_table = "ums_qualifying_head_templates"
        ordering = ["display_preference_no", "name"]

    def __str__(self) -> str:
        return self.name
