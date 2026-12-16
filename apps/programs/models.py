from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel
from apps.masters.models import (
    AcademicBatch,
    Department,
    EligibilityHead,
    Faculty,
    IntakeQuota,
)
from apps.qualifying_heads.models import QualifyingHeadTemplate


class ProgramLevel(TimeStampedSoftDeleteModel):
    """Program Level master (e.g., Under Graduate, Post Graduate, Ph.D.)."""

    name = models.CharField(max_length=255, db_index=True)
    display_order = models.PositiveIntegerField(default=1)
    is_phd = models.BooleanField(default=False)
    enrollment_level_code = models.CharField(max_length=50, blank=True, default="")

    class Meta:
        db_table = "ums_program_levels"
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name


class ProgramType(TimeStampedSoftDeleteModel):
    """Program Type mapped to a Program Level (e.g., B.E., M.Tech., Diploma)."""

    name = models.CharField(max_length=255, db_index=True)
    program_level = models.ForeignKey(
        ProgramLevel,
        on_delete=models.PROTECT,
        related_name="program_types",
    )
    is_merit_based = models.BooleanField(default=False)
    is_phd = models.BooleanField(default=False)

    class Meta:
        db_table = "ums_program_types"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Program(TimeStampedSoftDeleteModel):
    """Comprehensive University Program master spanning 6 configuration tabs."""

    RESULT_GRADE_BASED = "Grade Based"
    RESULT_MARKS_BASED = "Marks Based"
    RESULT_METHODOLOGY_CHOICES = [
        (RESULT_GRADE_BASED, "Grade Based"),
        (RESULT_MARKS_BASED, "Marks Based"),
    ]

    BIFURCATION_NONE = "None"
    BIFURCATION_SPECIALIZATION = "Specialization"
    BIFURCATION_BRANCH = "Branch"
    BIFURCATION_SUBJECT = "Subject"
    BIFURCATION_CHOICES = [
        (BIFURCATION_NONE, "None"),
        (BIFURCATION_SPECIALIZATION, "Specialization"),
        (BIFURCATION_BRANCH, "Branch"),
        (BIFURCATION_SUBJECT, "Subject"),
    ]

    DEGREE_SUBJECT_NONE = "None"
    DEGREE_SUBJECT_MAJOR = "Major"
    DEGREE_SUBJECT_MINOR = "Minor"
    DEGREE_SUBJECT_SPECIAL = "Special"
    DEGREE_SUBJECT_CHOICES = [
        (DEGREE_SUBJECT_NONE, "None"),
        (DEGREE_SUBJECT_MAJOR, "Major"),
        (DEGREE_SUBJECT_MINOR, "Minor"),
        (DEGREE_SUBJECT_SPECIAL, "Special"),
    ]

    # Tab 0: Basic details
    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.PROTECT,
        related_name="programs",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="programs",
    )
    name = models.CharField(max_length=255, db_index=True)
    code = models.CharField(max_length=100, db_index=True)
    enrollment_program_code = models.CharField(max_length=100, blank=True, default="")
    short_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    image = models.ImageField(upload_to="programs/images/", null=True, blank=True)
    is_merit_based = models.BooleanField(default=False)
    is_core_elective_course_included = models.BooleanField(default=False)
    is_major_minor_course_included = models.BooleanField(default=False)
    is_minor_degree = models.BooleanField(default=False)

    # Tab 1: Program Duration
    no_of_years = models.PositiveIntegerField(default=1)
    program_terms = models.PositiveIntegerField(default=2)
    max_program_terms_to_be_carried = models.PositiveIntegerField(default=2)
    program_term_duration = models.CharField(max_length=100, blank=True, default="6 Months")
    program_level = models.ForeignKey(
        ProgramLevel,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="programs",
    )
    program_type = models.ForeignKey(
        ProgramType,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="programs",
    )

    # Tab 2: Eligibility & Quota
    eligibility_heads = models.ManyToManyField(
        EligibilityHead,
        blank=True,
        related_name="programs",
    )
    is_quota_intake_enabled = models.BooleanField(default=False)
    intake_quota = models.ForeignKey(
        IntakeQuota,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="programs",
    )
    intake = models.PositiveIntegerField(null=True, blank=True)

    # Tab 3: Marksheet Exam
    exam_marksheet_prefix = models.CharField(max_length=100, blank=True, default="")
    marksheet_special_subject = models.CharField(max_length=255, blank=True, default="")
    is_display_ext_int_marks_marksheet = models.BooleanField(default=False)
    is_display_ncte_code_marksheet = models.BooleanField(default=False)
    is_display_special_course_marksheet = models.BooleanField(default=False)
    is_display_csv_special_course_marksheet = models.BooleanField(default=False)

    # Tab 4: Qualifying Head Templates
    qualifying_head_templates = models.ManyToManyField(
        QualifyingHeadTemplate,
        blank=True,
        related_name="programs",
    )

    # Tab 5: Degree Program & Rules
    degree_name = models.CharField(max_length=255, blank=True, default="")
    degree_name_line_two = models.CharField(max_length=255, blank=True, default="")
    degree_name_line_three = models.CharField(max_length=255, blank=True, default="")
    degree_name_line_four = models.CharField(max_length=255, blank=True, default="")
    total_credits = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    required_credits_for_degree = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    result_methodology = models.CharField(
        max_length=50,
        choices=RESULT_METHODOLOGY_CHOICES,
        default=RESULT_GRADE_BASED,
    )
    program_bifurcation_type = models.CharField(
        max_length=50,
        choices=BIFURCATION_CHOICES,
        default=BIFURCATION_NONE,
    )
    degree_file_number = models.PositiveIntegerField(null=True, blank=True)
    degree_subject_type = models.CharField(
        max_length=50,
        choices=DEGREE_SUBJECT_CHOICES,
        default=DEGREE_SUBJECT_NONE,
    )
    degree_special_subject = models.CharField(max_length=255, blank=True, default="")
    degree_sequence_number = models.PositiveIntegerField(null=True, blank=True)

    is_combined_degree = models.BooleanField(default=False)
    is_special_term_granting = models.BooleanField(default=False)
    is_parallel_learning_allowed = models.BooleanField(default=False)
    is_integrated_degree = models.BooleanField(default=False)
    is_direct_enrollment_allowed = models.BooleanField(default=False)
    is_only_for_admission_purpose = models.BooleanField(default=False)
    is_multiple_admission_batches_per_year = models.BooleanField(default=False)

    is_age_factor_for_admission = models.BooleanField(default=False)
    minimum_age_for_admission = models.PositiveIntegerField(null=True, blank=True)
    is_nep = models.BooleanField(default=False)

    application_type = models.CharField(max_length=50, blank=True, default="Regular")
    study_type = models.CharField(max_length=50, blank=True, default="Full Time")
    proposed_status = models.CharField(max_length=50, default="Approved")

    class Meta:
        db_table = "ums_programs"
        ordering = ["name", "code"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class ProgramSpecialization(TimeStampedSoftDeleteModel):
    """Specialization/Branch/Subject rows belonging to a Program (Tab 5)."""

    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name="specializations",
    )
    name = models.CharField(max_length=255)
    marksheet_display_name = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        db_table = "ums_program_specializations"
        ordering = ["id"]


class ProgramExitLevel(TimeStampedSoftDeleteModel):
    """NEP Exit Level qualification rows belonging to a Program (Tab 5)."""

    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name="exit_levels",
    )
    qualification_title = models.CharField(max_length=255)

    class Meta:
        db_table = "ums_program_exit_levels"
        ordering = ["id"]


class ProgramAcademicBatch(TimeStampedSoftDeleteModel):
    """Associates Programs with Academic Batches (used by Batch Carry Forward)."""

    program = models.ForeignKey(
        Program,
        on_delete=models.CASCADE,
        related_name="academic_batches",
    )
    academic_batch = models.ForeignKey(
        AcademicBatch,
        on_delete=models.PROTECT,
        related_name="program_mappings",
    )

    class Meta:
        db_table = "ums_program_academic_batches"
        constraints = [
            models.UniqueConstraint(
                fields=["program", "academic_batch"],
                name="uniq_program_academic_batch",
            )
        ]
        ordering = ["id"]
