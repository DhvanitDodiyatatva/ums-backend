from django.db import models

from apps.core.models import TimeStampedSoftDeleteModel
from apps.masters.models import AcademicBatch, BoardOfStudies, Faculty


class CourseGroup(TimeStampedSoftDeleteModel):
    """Logical grouping for courses (e.g., Core Group, Elective Basket)."""

    name = models.CharField(max_length=255, db_index=True)
    proposed_status = models.CharField(max_length=50, default="Approved")
    is_bos = models.BooleanField(default=False)

    class Meta:
        db_table = "ums_course_groups"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class CourseGroupPolicy(TimeStampedSoftDeleteModel):
    """Selection min/max course limits attached to a Course Group."""

    course_group = models.ForeignKey(
        CourseGroup,
        on_delete=models.PROTECT,
        related_name="policies",
    )
    name = models.CharField(max_length=255, db_index=True)
    min_courses = models.PositiveIntegerField(default=1)
    max_courses = models.PositiveIntegerField(default=1)
    proposed_status = models.CharField(max_length=50, default="Approved")
    is_bos = models.BooleanField(default=False)

    class Meta:
        db_table = "ums_course_group_policies"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Course(TimeStampedSoftDeleteModel):
    """University Course master with metadata, syllabus upload, and rich-text descriptors."""

    name = models.CharField(max_length=255, db_index=True)
    code = models.CharField(max_length=100, db_index=True)
    short_name = models.CharField(max_length=100, blank=True, default="")
    display_code = models.CharField(max_length=100, blank=True, default="")
    marksheet_name = models.CharField(max_length=255, blank=True, default="")
    paper_effective_year = models.CharField(max_length=20, blank=True, default="")
    specialization = models.CharField(max_length=255, blank=True, default="")
    pass_letter = models.CharField(max_length=20, blank=True, default="")
    fail_letter = models.CharField(max_length=20, blank=True, default="")
    description = models.TextField(blank=True, default="")
    course_objective = models.TextField(blank=True, default="")
    pedagogy = models.TextField(blank=True, default="")
    syllabus = models.FileField(upload_to="courses/syllabus/", null=True, blank=True)
    syllabus_text = models.TextField(blank=True, default="")

    is_practical = models.BooleanField(default=False)
    is_internal = models.BooleanField(default=False)
    is_calculated_for_gpa = models.BooleanField(default=True)
    is_only_fail_pass = models.BooleanField(default=False)
    is_head_level_combined_credit = models.BooleanField(default=False)

    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.PROTECT,
        related_name="courses",
    )
    bos = models.ForeignKey(
        BoardOfStudies,
        on_delete=models.PROTECT,
        related_name="courses",
    )
    proposed_status = models.CharField(max_length=50, default="Approved")

    class Meta:
        db_table = "ums_courses"
        ordering = ["name", "code"]

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class CourseEvaluationMatrix(TimeStampedSoftDeleteModel):
    """Credit, weekly hours, exam hours, and marks breakdown for a Course."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="evaluation_matrix",
    )
    name = models.CharField(max_length=255)
    theory_hrs_per_week = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    practical_hrs_per_week = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    tutorial_hrs_per_week = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    credits = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    external_theory_exam_hrs = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    external_practical_exam_hrs = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    internal_total_theory_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    internal_passing_theory_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    external_total_theory_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    external_passing_theory_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)

    internal_total_practical_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    internal_passing_practical_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    external_total_practical_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    external_passing_practical_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)

    final_total_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    final_passing_marks = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    head_combined_credit = models.BooleanField(default=False)

    class Meta:
        db_table = "ums_course_evaluation_matrices"
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.course.code} - {self.name}"


class CourseSyllabusDetail(TimeStampedSoftDeleteModel):
    """Course syllabus chapter/unit entry (Tab 2)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="syllabus_details",
    )
    content = models.TextField()
    content_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "ums_course_syllabus_details"
        ordering = ["order", "id"]


class CoursePracticalTutorialDetail(TimeStampedSoftDeleteModel):
    """Course practical/tutorial entry (Tab 3)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="practical_tutorials",
    )
    content = models.TextField()
    content_hours = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    order = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "ums_course_practical_tutorials"
        ordering = ["order", "id"]


class CourseReferenceBook(TimeStampedSoftDeleteModel):
    """Course reference book entry (Tab 4)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="reference_books",
    )
    book_name = models.CharField(max_length=255)
    reference_link = models.CharField(max_length=500, blank=True, default="")

    class Meta:
        db_table = "ums_course_reference_books"
        ordering = ["id"]


class CourseSupplementaryLearningMaterial(TimeStampedSoftDeleteModel):
    """Supplementary learning material entry (Tab 5)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="supplementary_materials",
    )
    name = models.CharField(max_length=255)
    material_link = models.CharField(max_length=500, blank=True, default="")

    class Meta:
        db_table = "ums_course_supplementary_materials"
        ordering = ["id"]


class CourseOutcome(TimeStampedSoftDeleteModel):
    """Course Outcome mapped to Syllabus units and Practicals with weightage % (Tab 6)."""

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="outcomes",
    )
    statement = models.TextField()
    weightage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    syllabus_details = models.ManyToManyField(
        CourseSyllabusDetail,
        blank=True,
        related_name="course_outcomes",
    )
    practical_tutorials = models.ManyToManyField(
        CoursePracticalTutorialDetail,
        blank=True,
        related_name="course_outcomes",
    )

    class Meta:
        db_table = "ums_course_outcomes"
        ordering = ["id"]


class CourseOffering(TimeStampedSoftDeleteModel):
    """Batch-level offering mapping a Course to a Program/Term and optional Group Policy."""

    academic_batch = models.ForeignKey(
        AcademicBatch,
        on_delete=models.PROTECT,
        related_name="course_offerings",
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="offerings",
    )
    # Program FK links offerings to Program master
    program = models.ForeignKey(
        "programs.Program",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="course_offerings",
    )
    program_name = models.CharField(max_length=255, blank=True, default="")
    program_code = models.CharField(max_length=100, blank=True, default="")
    program_level_name = models.CharField(max_length=150, blank=True, default="")
    term_number = models.PositiveIntegerField(default=1)
    term_name = models.CharField(max_length=100, default="Semester 1")
    is_core = models.BooleanField(default=True)
    is_elective = models.BooleanField(default=False)
    is_open_elective = models.BooleanField(default=False)
    is_university_elective = models.BooleanField(default=False)
    course_group_policy = models.ForeignKey(
        CourseGroupPolicy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="offerings",
    )

    class Meta:
        db_table = "ums_course_offerings"
        ordering = ["academic_batch", "term_number", "id"]
