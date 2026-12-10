from rest_framework import serializers

from apps.academic_years.models import AcademicYear
from apps.core.serializers import UmsModelSerializer


class AcademicYearSerializer(UmsModelSerializer):
    """Serializer for Academic Year matching live UMS API contract."""

    class Meta:
        model = AcademicYear
        fields = ("id", "encrypted_id", "name", "start_date", "end_date", "created_at", "updated_at")
        read_only_fields = ("id", "encrypted_id", "created_at", "updated_at")

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({"end_date": "End date must be after start date."})

        name = attrs.get("name")
        if name is not None:
            cleaned = name.strip()
            if not cleaned:
                raise serializers.ValidationError({"name": "Academic year name cannot be blank."})
            qs = AcademicYear.objects.filter(name__iexact=cleaned)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": f"Academic Year '{cleaned}' already exists."}
                )
            attrs["name"] = cleaned

        return attrs
