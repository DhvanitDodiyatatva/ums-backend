import json

from django.db import transaction
from rest_framework import serializers

from apps.core.crypto import encrypt_id
from apps.core.serializers import UmsModelSerializer
from apps.masters.models import (
    AcademicBatch,
    Department,
    EligibilityHead,
    Faculty,
    IntakeQuota,
)
from apps.masters.serializers import (
    AcademicBatchSerializer,
    EligibilityHeadSerializer,
    IntakeQuotaSerializer,
)
from apps.programs.models import (
    Program,
    ProgramAcademicBatch,
    ProgramExitLevel,
    ProgramLevel,
    ProgramSpecialization,
    ProgramType,
)
from apps.qualifying_heads.models import QualifyingHeadTemplate


class _JsonField(serializers.JSONField):
    """Accept JSON list/dict or JSON-encoded string from multipart FormData."""

    def to_internal_value(self, data):
        if isinstance(data, str):
            stripped = data.strip()
            if not stripped:
                return []
            try:
                return json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise serializers.ValidationError("Invalid JSON payload.") from exc
        return super().to_internal_value(data)


class ProgramLevelSerializer(UmsModelSerializer):
    class Meta:
        model = ProgramLevel
        fields = (
            "id",
            "encrypted_id",
            "name",
            "display_order",
            "is_phd",
            "enrollment_level_code",
            "is_approved",
            "is_deleted",
            "approval_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "is_deleted", "approval_date", "created_at", "updated_at")

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Program Level name cannot be blank.")
        qs = ProgramLevel.objects.filter(name__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(f"Program Level '{cleaned}' already exists.")
        return cleaned


class ProgramTypeSerializer(UmsModelSerializer):
    program_level_id = serializers.PrimaryKeyRelatedField(
        source="program_level",
        queryset=ProgramLevel.objects.all(),
    )
    program_level = ProgramLevelSerializer(read_only=True)

    class Meta:
        model = ProgramType
        fields = (
            "id",
            "encrypted_id",
            "name",
            "program_level_id",
            "program_level",
            "is_merit_based",
            "is_phd",
            "is_approved",
            "approval_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "encrypted_id", "program_level", "approval_date", "created_at", "updated_at")

    def validate_name(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Program Type name cannot be blank.")
        qs = ProgramType.objects.filter(name__iexact=cleaned)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(f"Program Type '{cleaned}' already exists.")
        return cleaned


class ProgramSpecializationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramSpecialization
        fields = ("id", "name", "marksheet_display_name")


class ProgramExitLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramExitLevel
        fields = ("id", "qualification_title")


class ProgramBasicSerializer(serializers.ModelSerializer):
    """Compact Program projection used by ?fields=basic (e.g., Academic Batch Carry Forward)."""

    encrypted_id = serializers.SerializerMethodField()

    class Meta:
        model = Program
        fields = (
            "id",
            "encrypted_id",
            "name",
            "code",
            "short_name",
            "degree_name",
            "no_of_years",
            "program_terms",
            "program_term_duration",
            "department_id",
            "program_type_id",
            "faculty_id",
            "program_level_id",
            "is_approved",
            "is_minor_degree",
            "is_nep",
            "is_direct_enrollment_allowed",
            "is_integrated_degree",
            "enrollment_program_code",
            "application_type",
            "study_type",
            "is_merit_based",
            "total_credits",
            "required_credits_for_degree",
        )

    def get_encrypted_id(self, obj) -> str:
        return encrypt_id(obj._meta.label_lower, obj.pk)


class ProgramSerializer(UmsModelSerializer):
    faculty_id = serializers.PrimaryKeyRelatedField(
        source="faculty",
        queryset=Faculty.objects.all(),
    )
    department_id = serializers.PrimaryKeyRelatedField(
        source="department",
        queryset=Department.objects.all(),
    )
    program_level_id = serializers.PrimaryKeyRelatedField(
        source="program_level",
        queryset=ProgramLevel.objects.all(),
        allow_null=True,
        required=False,
    )
    program_type_id = serializers.PrimaryKeyRelatedField(
        source="program_type",
        queryset=ProgramType.objects.all(),
        allow_null=True,
        required=False,
    )
    intake_quota_id = serializers.PrimaryKeyRelatedField(
        source="intake_quota",
        queryset=IntakeQuota.objects.all(),
        allow_null=True,
        required=False,
    )

    faculty_data = serializers.SerializerMethodField()
    department_name = serializers.CharField(source="department.name", read_only=True)
    program_level_name = serializers.CharField(source="program_level.name", read_only=True, default="")
    program_type_name = serializers.CharField(source="program_type.name", read_only=True, default="")
    eligibility_head_data = EligibilityHeadSerializer(
        source="eligibility_heads", many=True, read_only=True
    )
    qualifying_head_template_data = serializers.SerializerMethodField()
    program_intake_data = IntakeQuotaSerializer(source="intake_quota", read_only=True)
    program_specializations_data = ProgramSpecializationSerializer(
        source="specializations", many=True, read_only=True
    )
    program_exit_level_data = ProgramExitLevelSerializer(
        source="exit_levels", many=True, read_only=True
    )
    academic_batch_data = serializers.SerializerMethodField()

    eligibility_head_ids = _JsonField(required=False, write_only=True)
    qualifying_head_template_ids = _JsonField(required=False, write_only=True)
    academic_batch_ids = _JsonField(required=False, write_only=True)
    program_specializations = _JsonField(required=False, write_only=True)
    program_exit_levels = _JsonField(required=False, write_only=True)
    clear_image = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = Program
        fields = (
            "id",
            "encrypted_id",
            "image",
            "name",
            "degree_name",
            "degree_name_line_two",
            "degree_name_line_three",
            "degree_name_line_four",
            "description",
            "code",
            "enrollment_program_code",
            "short_name",
            "no_of_years",
            "program_terms",
            "max_program_terms_to_be_carried",
            "program_term_duration",
            "exam_marksheet_prefix",
            "marksheet_special_subject",
            "is_merit_based",
            "is_core_elective_course_included",
            "is_major_minor_course_included",
            "is_minor_degree",
            "total_credits",
            "required_credits_for_degree",
            "result_methodology",
            "program_bifurcation_type",
            "degree_file_number",
            "degree_subject_type",
            "degree_special_subject",
            "degree_sequence_number",
            "is_combined_degree",
            "is_special_term_granting",
            "is_parallel_learning_allowed",
            "is_integrated_degree",
            "is_direct_enrollment_allowed",
            "is_only_for_admission_purpose",
            "is_multiple_admission_batches_per_year",
            "is_display_ncte_code_marksheet",
            "is_display_special_course_marksheet",
            "is_display_csv_special_course_marksheet",
            "is_display_ext_int_marks_marksheet",
            "is_age_factor_for_admission",
            "minimum_age_for_admission",
            "is_nep",
            "is_quota_intake_enabled",
            "intake",
            "intake_quota_id",
            "program_intake_data",
            "department_id",
            "department_name",
            "faculty_id",
            "faculty_data",
            "program_level_id",
            "program_level_name",
            "program_type_id",
            "program_type_name",
            "eligibility_head_data",
            "qualifying_head_template_data",
            "program_specializations_data",
            "program_exit_level_data",
            "academic_batch_data",
            "eligibility_head_ids",
            "qualifying_head_template_ids",
            "academic_batch_ids",
            "program_specializations",
            "program_exit_levels",
            "clear_image",
            "application_type",
            "study_type",
            "proposed_status",
            "is_approved",
            "approval_date",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "encrypted_id",
            "faculty_data",
            "department_name",
            "program_level_name",
            "program_type_name",
            "eligibility_head_data",
            "qualifying_head_template_data",
            "program_intake_data",
            "program_specializations_data",
            "program_exit_level_data",
            "academic_batch_data",
            "approval_date",
            "created_at",
            "updated_at",
        )

    def get_faculty_data(self, obj):
        return {"id": obj.faculty_id, "name": obj.faculty.name, "code": obj.faculty.code}

    def get_qualifying_head_template_data(self, obj):
        return [
            {"id": tpl.id, "encrypted_id": encrypt_id(tpl._meta.label_lower, tpl.pk), "name": tpl.name}
            for tpl in obj.qualifying_head_templates.all()
        ]

    def get_academic_batch_data(self, obj):
        batches = [m.academic_batch for m in obj.academic_batches.select_related("academic_batch").all()]
        return AcademicBatchSerializer(batches, many=True).data

    def validate(self, attrs):
        code = attrs.get("code")
        if code is not None:
            cleaned_code = code.strip()
            if not cleaned_code:
                raise serializers.ValidationError({"code": "Program code cannot be blank."})
            qs = Program.objects.filter(code__iexact=cleaned_code)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"code": f"Program with code '{cleaned_code}' already exists."}
                )
            attrs["code"] = cleaned_code

        level = attrs.get("program_level", getattr(self.instance, "program_level", None))
        ptype = attrs.get("program_type", getattr(self.instance, "program_type", None))
        if level and ptype and ptype.program_level_id != level.id:
            raise serializers.ValidationError(
                {"program_type_id": "Selected Program Type does not belong to the selected Program Level."}
            )

        quota_enabled = attrs.get(
            "is_quota_intake_enabled",
            getattr(self.instance, "is_quota_intake_enabled", False),
        )
        quota = attrs.get("intake_quota", getattr(self.instance, "intake_quota", None))
        if quota_enabled and quota is None:
            raise serializers.ValidationError(
                {"intake_quota_id": "Intake Quota is required when quota intake is enabled."}
            )
        if not quota_enabled:
            attrs["intake_quota"] = None

        age_enabled = attrs.get(
            "is_age_factor_for_admission",
            getattr(self.instance, "is_age_factor_for_admission", False),
        )
        min_age = attrs.get(
            "minimum_age_for_admission",
            getattr(self.instance, "minimum_age_for_admission", None),
        )
        if age_enabled and (min_age is None or min_age <= 0):
            raise serializers.ValidationError(
                {"minimum_age_for_admission": "Minimum Age must be greater than 0 when age factor is enabled."}
            )
        if not age_enabled:
            attrs["minimum_age_for_admission"] = None

        return attrs

    def _sync_nested(self, program: Program, nested_data: dict) -> None:
        if "eligibility_head_ids" in nested_data:
            ids = nested_data["eligibility_head_ids"] or []
            program.eligibility_heads.set(EligibilityHead.objects.filter(pk__in=ids))

        if "qualifying_head_template_ids" in nested_data:
            ids = nested_data["qualifying_head_template_ids"] or []
            program.qualifying_head_templates.set(QualifyingHeadTemplate.objects.filter(pk__in=ids))

        if "academic_batch_ids" in nested_data:
            batch_ids = [int(b) for b in (nested_data["academic_batch_ids"] or [])]
            ProgramAcademicBatch.objects.filter(program=program).exclude(
                academic_batch_id__in=batch_ids
            ).delete()
            for bid in batch_ids:
                if AcademicBatch.objects.filter(pk=bid).exists():
                    ProgramAcademicBatch.objects.get_or_create(
                        program=program, academic_batch_id=bid
                    )

        if "program_specializations" in nested_data:
            rows = nested_data["program_specializations"] or []
            program.specializations.all().delete()
            to_create = [
                ProgramSpecialization(
                    program=program,
                    name=str(r.get("name", "")).strip(),
                    marksheet_display_name=str(r.get("marksheet_display_name", "")).strip(),
                )
                for r in rows
                if str(r.get("name", "")).strip()
            ]
            if to_create:
                ProgramSpecialization.objects.bulk_create(to_create)

        if "program_exit_levels" in nested_data:
            rows = nested_data["program_exit_levels"] or []
            program.exit_levels.all().delete()
            if program.is_nep:
                to_create = [
                    ProgramExitLevel(
                        program=program,
                        qualification_title=str(r.get("qualification_title", "")).strip(),
                    )
                    for r in rows
                    if str(r.get("qualification_title", "")).strip()
                ]
                if to_create:
                    ProgramExitLevel.objects.bulk_create(to_create)

    @transaction.atomic
    def create(self, validated_data):
        nested_keys = (
            "eligibility_head_ids",
            "qualifying_head_template_ids",
            "academic_batch_ids",
            "program_specializations",
            "program_exit_levels",
        )
        nested = {k: validated_data.pop(k) for k in nested_keys if k in validated_data}
        validated_data.pop("clear_image", False)
        program = super().create(validated_data)
        self._sync_nested(program, nested)
        return program

    @transaction.atomic
    def update(self, instance, validated_data):
        nested_keys = (
            "eligibility_head_ids",
            "qualifying_head_template_ids",
            "academic_batch_ids",
            "program_specializations",
            "program_exit_levels",
        )
        nested = {k: validated_data.pop(k) for k in nested_keys if k in validated_data}
        clear_image = validated_data.pop("clear_image", False)
        if clear_image:
            if instance.image:
                instance.image.delete(save=False)
            validated_data["image"] = None
        program = super().update(instance, validated_data)
        self._sync_nested(program, nested)
        return program
