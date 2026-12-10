from rest_framework import serializers

from apps.core.serializers import UmsModelSerializer
from apps.masters.models import (
    AcademicBatch,
    BoardOfStudies,
    Department,
    EligibilityHead,
    Faculty,
    InputType,
    IntakeQuota,
)


def _assert_unique_ci(model_cls, field_name: str, value: str, instance=None, label: str | None = None) -> None:
    qs = model_cls.objects.filter(**{f"{field_name}__iexact": value.strip()})
    if instance is not None:
        qs = qs.exclude(pk=instance.pk)
    if qs.exists():
        raise serializers.ValidationError({field_name: f"{label or field_name} '{value}' already exists."})


class AcademicBatchSerializer(UmsModelSerializer):
    class Meta:
        model = AcademicBatch
        fields = (
            "id",
            "encrypted_id",
            "name",
            "start_date",
            "end_date",
            "is_approved",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end <= start:
            raise serializers.ValidationError({"end_date": "End date must be after start date."})

        name = attrs.get("name")
        if name:
            _assert_unique_ci(AcademicBatch, "name", name, self.instance, "Academic Batch name")
        return attrs


class FacultySerializer(UmsModelSerializer):
    class Meta:
        model = Faculty
        fields = (
            "id",
            "encrypted_id",
            "name",
            "code",
            "short_name",
            "degree_code",
            "degree_sequence_number",
            "is_approved",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(Faculty, "name", attrs["name"], self.instance, "Faculty name")
        if "code" in attrs:
            _assert_unique_ci(Faculty, "code", attrs["code"], self.instance, "Faculty code")
        return attrs


class BoardOfStudiesSerializer(UmsModelSerializer):
    faculty_id = serializers.PrimaryKeyRelatedField(
        source="faculty",
        queryset=Faculty.objects.all(),
    )
    faculty_name = serializers.CharField(source="faculty.name", read_only=True)

    class Meta:
        model = BoardOfStudies
        fields = (
            "id",
            "encrypted_id",
            "name",
            "faculty_id",
            "faculty_name",
            "description",
            "bos_chair",
            "bos_member",
            "is_approved",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "faculty_name", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(BoardOfStudies, "name", attrs["name"], self.instance, "BOS name")
        return attrs


class DepartmentSerializer(UmsModelSerializer):
    faculty_id = serializers.PrimaryKeyRelatedField(
        source="faculty",
        queryset=Faculty.objects.all(),
        allow_null=True,
        required=False,
    )
    faculty_name = serializers.CharField(source="faculty.name", read_only=True, default="")

    class Meta:
        model = Department
        fields = (
            "id",
            "encrypted_id",
            "name",
            "code",
            "faculty_id",
            "faculty_name",
            "is_academic_department",
            "is_university",
            "is_approved",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "faculty_name", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(Department, "name", attrs["name"], self.instance, "Department name")
        return attrs


class EligibilityHeadSerializer(UmsModelSerializer):
    class Meta:
        model = EligibilityHead
        fields = ("id", "encrypted_id", "name", "is_approved", "approval_date", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "approval_date", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(EligibilityHead, "name", attrs["name"], self.instance, "Eligibility Head name")
        return attrs


class IntakeQuotaSerializer(UmsModelSerializer):
    class Meta:
        model = IntakeQuota
        fields = ("id", "encrypted_id", "name", "code", "percentage", "is_approved", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(IntakeQuota, "name", attrs["name"], self.instance, "Intake Quota name")
        pct = attrs.get("percentage")
        if pct is not None and (pct < 0 or pct > 100):
            raise serializers.ValidationError({"percentage": "Percentage must be between 0 and 100."})
        return attrs


class InputTypeSerializer(UmsModelSerializer):
    class Meta:
        model = InputType
        fields = (
            "id",
            "encrypted_id",
            "name",
            "short_code",
            "is_multiple_selection",
            "is_choice",
            "is_approved",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate(self, attrs):
        if "name" in attrs:
            _assert_unique_ci(InputType, "name", attrs["name"], self.instance, "Input Type name")
        if "short_code" in attrs:
            attrs["short_code"] = attrs["short_code"].strip().upper()
            _assert_unique_ci(InputType, "short_code", attrs["short_code"], self.instance, "Short code")
        return attrs
