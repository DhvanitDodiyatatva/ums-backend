from rest_framework import serializers

from apps.core.serializers import UmsModelSerializer
from apps.courses.models import (
    Course,
    CourseEvaluationMatrix,
    CourseGroup,
    CourseGroupPolicy,
    CourseOffering,
    CourseOutcome,
    CoursePracticalTutorialDetail,
    CourseReferenceBook,
    CourseSyllabusDetail,
    CourseSupplementaryLearningMaterial,
)
from apps.masters.models import BoardOfStudies, Faculty


class CourseGroupSerializer(UmsModelSerializer):
    class Meta:
        model = CourseGroup
        fields = (
            "id",
            "encrypted_id",
            "name",
            "is_approved",
            "proposed_status",
            "is_bos",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Group name cannot be blank.")
        qs = CourseGroup.objects.filter(name__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(f"Course Group '{cleaned}' already exists.")
        return cleaned


class CourseGroupPolicySerializer(UmsModelSerializer):
    course_group_id = serializers.PrimaryKeyRelatedField(
        source="course_group",
        queryset=CourseGroup.objects.all(),
    )
    course_group_name = serializers.CharField(source="course_group.name", read_only=True)

    class Meta:
        model = CourseGroupPolicy
        fields = (
            "id",
            "encrypted_id",
            "course_group_id",
            "course_group_name",
            "name",
            "min_courses",
            "max_courses",
            "is_approved",
            "proposed_status",
            "is_bos",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "course_group_name", "created_at", "updated_at")

    def validate(self, attrs):
        min_c = attrs.get("min_courses", getattr(self.instance, "min_courses", 1))
        max_c = attrs.get("max_courses", getattr(self.instance, "max_courses", 1))
        if min_c > max_c:
            raise serializers.ValidationError(
                {"max_courses": "Max Course must be greater than or equal to Min Course."}
            )
        name = attrs.get("name")
        if name is not None:
            cleaned = name.strip()
            if not cleaned:
                raise serializers.ValidationError({"name": "Group Policy name cannot be blank."})
            qs = CourseGroupPolicy.objects.filter(name__iexact=cleaned)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": f"Course Group Policy '{cleaned}' already exists."}
                )
            attrs["name"] = cleaned
        return attrs


class CourseEvaluationMatrixSerializer(UmsModelSerializer):
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.all(), required=False)

    class Meta:
        model = CourseEvaluationMatrix
        fields = (
            "id",
            "encrypted_id",
            "course",
            "name",
            "theory_hrs_per_week",
            "practical_hrs_per_week",
            "tutorial_hrs_per_week",
            "credits",
            "external_theory_exam_hrs",
            "external_practical_exam_hrs",
            "internal_total_theory_marks",
            "internal_passing_theory_marks",
            "external_total_theory_marks",
            "external_passing_theory_marks",
            "internal_total_practical_marks",
            "internal_passing_practical_marks",
            "external_total_practical_marks",
            "external_passing_practical_marks",
            "final_total_marks",
            "final_passing_marks",
            "head_combined_credit",
            "is_approved",
            "is_deleted",
            "approval_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "is_deleted", "approval_date", "created_at", "updated_at")

    def validate(self, attrs):
        checks = [
            ("internal_passing_theory_marks", "internal_total_theory_marks", "Internal Theory"),
            ("external_passing_theory_marks", "external_total_theory_marks", "External Theory"),
            ("internal_passing_practical_marks", "internal_total_practical_marks", "Internal Practical"),
            ("external_passing_practical_marks", "external_total_practical_marks", "External Practical"),
            ("final_passing_marks", "final_total_marks", "Final"),
        ]
        for pass_field, total_field, label in checks:
            p_val = attrs.get(pass_field, getattr(self.instance, pass_field, 0))
            t_val = attrs.get(total_field, getattr(self.instance, total_field, 0))
            if p_val > t_val:
                raise serializers.ValidationError(
                    {pass_field: f"{label} passing marks cannot exceed total marks."}
                )
        return attrs


class CourseSerializer(UmsModelSerializer):
    faculty_id = serializers.PrimaryKeyRelatedField(
        source="faculty",
        queryset=Faculty.objects.all(),
    )
    bos_id = serializers.PrimaryKeyRelatedField(
        source="bos",
        queryset=BoardOfStudies.objects.all(),
    )
    faculty_name = serializers.CharField(source="faculty.name", read_only=True)
    bos_name = serializers.CharField(source="bos.name", read_only=True)
    evaluation_matrix = CourseEvaluationMatrixSerializer(many=True, read_only=True)
    clear_syllabus = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = Course
        fields = (
            "id",
            "encrypted_id",
            "evaluation_matrix",
            "name",
            "description",
            "code",
            "short_name",
            "display_code",
            "marksheet_name",
            "paper_effective_year",
            "specialization",
            "pass_letter",
            "fail_letter",
            "is_calculated_for_gpa",
            "is_only_fail_pass",
            "is_practical",
            "is_internal",
            "is_head_level_combined_credit",
            "syllabus",
            "syllabus_text",
            "course_objective",
            "pedagogy",
            "faculty_id",
            "faculty_name",
            "bos_id",
            "bos_name",
            "is_approved",
            "is_deleted",
            "approval_date",
            "proposed_status",
            "clear_syllabus",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "encrypted_id",
            "evaluation_matrix",
            "faculty_name",
            "bos_name",
            "is_deleted",
            "approval_date",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):
        code = attrs.get("code")
        if code is not None:
            cleaned_code = code.strip()
            if not cleaned_code:
                raise serializers.ValidationError({"code": "Course code cannot be blank."})
            qs = Course.objects.filter(code__iexact=cleaned_code)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"code": f"Course with code '{cleaned_code}' already exists."}
                )
            attrs["code"] = cleaned_code
        return attrs

    def create(self, validated_data):
        validated_data.pop("clear_syllabus", False)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        clear_syllabus = validated_data.pop("clear_syllabus", False)
        if clear_syllabus:
            if instance.syllabus:
                instance.syllabus.delete(save=False)
            validated_data["syllabus"] = None
        return super().update(instance, validated_data)


class CourseSyllabusDetailSerializer(UmsModelSerializer):
    class Meta:
        model = CourseSyllabusDetail
        fields = ("id", "encrypted_id", "course_id", "content", "content_hours", "order", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "course_id", "created_at", "updated_at")


class CoursePracticalTutorialDetailSerializer(UmsModelSerializer):
    class Meta:
        model = CoursePracticalTutorialDetail
        fields = ("id", "encrypted_id", "course_id", "content", "content_hours", "order", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "course_id", "created_at", "updated_at")


class CourseReferenceBookSerializer(UmsModelSerializer):
    class Meta:
        model = CourseReferenceBook
        fields = ("id", "encrypted_id", "course_id", "book_name", "reference_link", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "course_id", "created_at", "updated_at")


class CourseSupplementaryMaterialSerializer(UmsModelSerializer):
    class Meta:
        model = CourseSupplementaryLearningMaterial
        fields = ("id", "encrypted_id", "course_id", "name", "material_link", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "course_id", "created_at", "updated_at")


class CourseOutcomeSerializer(UmsModelSerializer):
    syllabus_detail_ids = serializers.PrimaryKeyRelatedField(
        source="syllabus_details",
        many=True,
        read_only=True,
    )
    practical_tutorial_ids = serializers.PrimaryKeyRelatedField(
        source="practical_tutorials",
        many=True,
        read_only=True,
    )

    class Meta:
        model = CourseOutcome
        fields = (
            "id",
            "encrypted_id",
            "course_id",
            "statement",
            "weightage",
            "syllabus_detail_ids",
            "practical_tutorial_ids",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class CourseOfferingSerializer(UmsModelSerializer):
    academic_batch_name = serializers.CharField(source="academic_batch.name", read_only=True)
    program_id = serializers.IntegerField(source="program.id", read_only=True, allow_null=True)
    program_name = serializers.SerializerMethodField()
    program_code = serializers.SerializerMethodField()
    program_level_name = serializers.SerializerMethodField()
    course_group_policy_name = serializers.CharField(
        source="course_group_policy.name",
        read_only=True,
        default="",
    )

    class Meta:
        model = CourseOffering
        fields = (
            "id",
            "encrypted_id",
            "academic_batch_id",
            "academic_batch_name",
            "program_id",
            "program_name",
            "program_code",
            "program_level_name",
            "term_number",
            "term_name",
            "is_core",
            "is_elective",
            "is_open_elective",
            "is_university_elective",
            "course_group_policy_id",
            "course_group_policy_name",
            "created_at",
        )
        read_only_fields = fields

    def get_program_name(self, obj) -> str:
        return obj.program.name if obj.program else obj.program_name

    def get_program_code(self, obj) -> str:
        return obj.program.code if obj.program else obj.program_code

    def get_program_level_name(self, obj) -> str:
        if obj.program and obj.program.program_level:
            return obj.program.program_level.name
        return obj.program_level_name
