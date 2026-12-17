from rest_framework import serializers

from apps.batch_carry_forward.models import BatchCarryForwardLog
from apps.core.serializers import UmsModelSerializer
from apps.masters.models import AcademicBatch
from apps.programs.models import Program


class BatchCarryForwardSubmitSerializer(serializers.Serializer):
    """Validate Academic Batch Carry Forward submission payload."""

    from_academic_batch_id = serializers.IntegerField(min_value=1)
    to_academic_batch_id = serializers.IntegerField(min_value=1)
    is_mapped_course_carried_forward = serializers.BooleanField(default=False)
    program_ids = serializers.ListField(
        child=serializers.IntegerField(min_value=1),
        allow_empty=False,
    )

    def validate(self, attrs):
        from_id = attrs["from_academic_batch_id"]
        to_id = attrs["to_academic_batch_id"]
        if from_id == to_id:
            raise serializers.ValidationError(
                {"to_academic_batch_id": "To Academic Batch must differ from From Academic Batch."}
            )

        from_batch = AcademicBatch.objects.filter(pk=from_id).first()
        if not from_batch:
            raise serializers.ValidationError(
                {"from_academic_batch_id": "Selected From Academic Batch does not exist."}
            )

        to_batch = AcademicBatch.objects.filter(pk=to_id).first()
        if not to_batch:
            raise serializers.ValidationError(
                {"to_academic_batch_id": "Selected To Academic Batch does not exist."}
            )

        program_ids = list(dict.fromkeys(attrs["program_ids"]))
        found_count = Program.objects.filter(pk__in=program_ids).count()
        if found_count != len(program_ids):
            raise serializers.ValidationError(
                {"program_ids": "One or more selected Programs do not exist."}
            )

        attrs["from_batch"] = from_batch
        attrs["to_batch"] = to_batch
        attrs["program_ids"] = program_ids
        return attrs


class BatchCarryForwardLogSerializer(UmsModelSerializer):
    from_academic_batch_name = serializers.CharField(
        source="from_academic_batch.name", read_only=True
    )
    to_academic_batch_name = serializers.CharField(
        source="to_academic_batch.name", read_only=True
    )
    executed_by_name = serializers.CharField(
        source="executed_by.full_name", read_only=True, default="Super Admin"
    )

    class Meta:
        model = BatchCarryForwardLog
        fields = (
            "id",
            "encrypted_id",
            "from_academic_batch_id",
            "from_academic_batch_name",
            "to_academic_batch_id",
            "to_academic_batch_name",
            "is_mapped_course_carried_forward",
            "programs_carried_count",
            "programs_skipped_count",
            "offerings_carried_count",
            "offerings_skipped_count",
            "executed_by_name",
            "created_at",
        )
        read_only_fields = fields
