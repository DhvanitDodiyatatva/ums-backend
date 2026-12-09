from apps.academic_years.models import AcademicYear
from apps.academic_years.serializers import AcademicYearSerializer
from apps.core.viewsets import UmsModelViewSet


class AcademicYearViewSet(UmsModelViewSet):
    """CRUD API for Academic Year."""

    queryset = AcademicYear.objects.all()
    serializer_class = AcademicYearSerializer
    search_fields = ("name",)
    ordering_fields = ("id", "name", "start_date", "end_date", "created_at", "updated_at")
