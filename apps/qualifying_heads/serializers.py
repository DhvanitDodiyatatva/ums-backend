import json

from django.db import transaction
from rest_framework import serializers

from apps.core.crypto import encrypt_id
from apps.core.serializers import UmsModelSerializer
from apps.masters.models import EligibilityHead, InputType
from apps.masters.serializers import EligibilityHeadSerializer, InputTypeSerializer
from apps.qualifying_heads.models import (
    QualifyingHead,
    QualifyingHeadChoice,
    QualifyingHeadTemplate,
)
from apps.qualifying_heads.services import sync_qualifying_head_choices


class _JsonOrListField(serializers.ListField):
    """Accept either a JSON array or a JSON-encoded string from multipart FormData."""

    def to_internal_value(self, data):
        if isinstance(data, str):
            stripped = data.strip()
            if not stripped:
                data = []
            else:
                try:
                    data = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise serializers.ValidationError("Invalid JSON array value.") from exc
        return super().to_internal_value(data)


class QualifyingHeadChoiceSerializer(UmsModelSerializer):
    class Meta:
        model = QualifyingHeadChoice
        fields = ("id", "encrypted_id", "name", "is_approved", "created_at", "updated_at")
        read_only_fields = fields


class QualifyingHeadCompactSerializer(serializers.ModelSerializer):
    encrypted_id = serializers.SerializerMethodField()

    class Meta:
        model = QualifyingHead
        fields = ("id", "encrypted_id", "name", "label")

    def get_encrypted_id(self, obj) -> str:
        return encrypt_id(obj._meta.label_lower, obj.pk)


class QualifyingHeadSerializer(UmsModelSerializer):
    input_type_id = serializers.PrimaryKeyRelatedField(
        source="input_type",
        queryset=InputType.objects.all(),
    )
    input_type = InputTypeSerializer(read_only=True)
    choice_data = QualifyingHeadChoiceSerializer(source="choices", many=True, read_only=True)
    visible_head_on_true_data = QualifyingHeadCompactSerializer(
        source="visible_head_on_true",
        many=True,
        read_only=True,
    )
    visible_head_on_false_data = QualifyingHeadCompactSerializer(
        source="visible_head_on_false",
        many=True,
        read_only=True,
    )

    choices = _JsonOrListField(
        child=serializers.CharField(max_length=255, allow_blank=False),
        required=False,
        write_only=True,
    )
    visible_head_on_true_ids = _JsonOrListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        write_only=True,
    )
    visible_head_on_false_ids = _JsonOrListField(
        child=serializers.IntegerField(min_value=1),
        required=False,
        write_only=True,
    )
    clear_example_document = serializers.BooleanField(required=False, write_only=True, default=False)

    class Meta:
        model = QualifyingHead
        fields = (
            "id",
            "encrypted_id",
            "is_approved",
            "name",
            "label",
            "description",
            "note_for_students",
            "input_type_id",
            "input_type",
            "preference_no",
            "is_compulsory",
            "is_document_upload_required",
            "is_considered_in_merit",
            "is_tie_breaker_evaluation_head",
            "tie_breaker_evaluation_no",
            "is_example_document",
            "example_document",
            "is_exempted_from_entrance_exam",
            "is_template_compulsory",
            "choice_data",
            "visible_head_on_true_data",
            "visible_head_on_false_data",
            "choices",
            "visible_head_on_true_ids",
            "visible_head_on_false_ids",
            "clear_example_document",
            "created_at",
            "updated_at",
            "approval_date",
        )
        read_only_fields = (
            "id",
            "encrypted_id",
            "input_type",
            "choice_data",
            "visible_head_on_true_data",
            "visible_head_on_false_data",
            "created_at",
            "updated_at",
            "approval_date",
        )

    def validate(self, attrs):
        name = attrs.get("name")
        if name is not None:
            cleaned = name.strip()
            if not cleaned:
                raise serializers.ValidationError({"name": "Qualifying Head name cannot be blank."})
            qs = QualifyingHead.objects.filter(name__iexact=cleaned)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": f"Qualifying Head '{cleaned}' already exists."}
                )
            attrs["name"] = cleaned

        input_type = attrs.get("input_type", getattr(self.instance, "input_type", None))
        is_tie = attrs.get(
            "is_tie_breaker_evaluation_head",
            getattr(self.instance, "is_tie_breaker_evaluation_head", False),
        )
        tie_no = attrs.get(
            "tie_breaker_evaluation_no",
            getattr(self.instance, "tie_breaker_evaluation_no", None),
        )
        if is_tie and (tie_no is None or tie_no <= 0):
            raise serializers.ValidationError(
                {"tie_breaker_evaluation_no": "Tie breaker evaluation number must be greater than 0."}
            )
        if not is_tie:
            attrs["tie_breaker_evaluation_no"] = None

        if input_type and input_type.is_choice:
            if "choices" in attrs:
                cleaned_choices = [c.strip() for c in attrs["choices"] if c.strip()]
                if not cleaned_choices:
                    raise serializers.ValidationError(
                        {"choices": "At least one choice is required for this Input Type."}
                    )
                attrs["choices"] = cleaned_choices
            elif self.instance is None or not self.instance.choices.exists():
                raise serializers.ValidationError(
                    {"choices": "At least one choice is required for this Input Type."}
                )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        choices = validated_data.pop("choices", [])
        true_ids = validated_data.pop("visible_head_on_true_ids", [])
        false_ids = validated_data.pop("visible_head_on_false_ids", [])
        validated_data.pop("clear_example_document", False)

        if not validated_data.get("is_example_document"):
            validated_data["example_document"] = None

        head = super().create(validated_data)

        if head.input_type.is_choice:
            sync_qualifying_head_choices(head, choices)

        if head.input_type.short_code == "CB":
            if true_ids:
                head.visible_head_on_true.set(QualifyingHead.objects.filter(pk__in=true_ids))
            if false_ids:
                head.visible_head_on_false.set(QualifyingHead.objects.filter(pk__in=false_ids))

        return head

    @transaction.atomic
    def update(self, instance, validated_data):
        choices = validated_data.pop("choices", None)
        true_ids = validated_data.pop("visible_head_on_true_ids", None)
        false_ids = validated_data.pop("visible_head_on_false_ids", None)
        clear_doc = validated_data.pop("clear_example_document", False)

        is_example = validated_data.get("is_example_document", instance.is_example_document)
        if not is_example or clear_doc:
            if instance.example_document:
                instance.example_document.delete(save=False)
            validated_data["example_document"] = None

        head = super().update(instance, validated_data)

        if head.input_type.is_choice:
            if choices is not None:
                sync_qualifying_head_choices(head, choices)
        else:
            head.choices.all().delete()

        if head.input_type.short_code == "CB":
            if true_ids is not None:
                head.visible_head_on_true.set(
                    QualifyingHead.objects.filter(pk__in=true_ids).exclude(pk=head.pk)
                )
            if false_ids is not None:
                head.visible_head_on_false.set(
                    QualifyingHead.objects.filter(pk__in=false_ids).exclude(pk=head.pk)
                )
        else:
            head.visible_head_on_true.clear()
            head.visible_head_on_false.clear()

        return head


class QualifyingHeadTemplateSerializer(UmsModelSerializer):
    qualifying_head_data = QualifyingHeadCompactSerializer(
        source="qualifying_heads",
        many=True,
        read_only=True,
    )
    eligibility_head_data = EligibilityHeadSerializer(
        source="eligibility_heads",
        many=True,
        read_only=True,
    )
    qualifying_head_ids = serializers.PrimaryKeyRelatedField(
        source="qualifying_heads",
        queryset=QualifyingHead.objects.all(),
        many=True,
        write_only=True,
    )
    eligibility_head_ids = serializers.PrimaryKeyRelatedField(
        source="eligibility_heads",
        queryset=EligibilityHead.objects.all(),
        many=True,
        required=False,
        write_only=True,
    )

    class Meta:
        model = QualifyingHeadTemplate
        fields = (
            "id",
            "encrypted_id",
            "name",
            "is_approved",
            "display_preference_no",
            "is_eligibility_dependent",
            "is_employer",
            "is_add_more",
            "is_template_compulsory",
            "is_required_for_merit",
            "qualifying_head_data",
            "eligibility_head_data",
            "qualifying_head_ids",
            "eligibility_head_ids",
            "created_at",
            "updated_at",
            "approval_date",
        )
        read_only_fields = (
            "id",
            "encrypted_id",
            "qualifying_head_data",
            "eligibility_head_data",
            "created_at",
            "updated_at",
            "approval_date",
        )

    def validate(self, attrs):
        name = attrs.get("name")
        if name is not None:
            cleaned = name.strip()
            if not cleaned:
                raise serializers.ValidationError({"name": "Template name cannot be blank."})
            qs = QualifyingHeadTemplate.objects.filter(name__iexact=cleaned)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": f"Qualifying Head Template '{cleaned}' already exists."}
                )
            attrs["name"] = cleaned

        if "qualifying_heads" in attrs and len(attrs["qualifying_heads"]) == 0:
            raise serializers.ValidationError(
                {"qualifying_head_ids": "Select at least one Qualifying Head."}
            )
        if not attrs.get("is_eligibility_dependent", getattr(self.instance, "is_eligibility_dependent", False)):
            attrs["eligibility_heads"] = []
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        qh_list = validated_data.pop("qualifying_heads", [])
        eh_list = validated_data.pop("eligibility_heads", [])
        template = super().create(validated_data)
        template.qualifying_heads.set(qh_list)
        template.eligibility_heads.set(eh_list)
        return template

    @transaction.atomic
    def update(self, instance, validated_data):
        qh_list = validated_data.pop("qualifying_heads", None)
        eh_list = validated_data.pop("eligibility_heads", None)
        template = super().update(instance, validated_data)
        if qh_list is not None:
            template.qualifying_heads.set(qh_list)
        if eh_list is not None:
            template.eligibility_heads.set(eh_list)
        return template
