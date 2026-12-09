from apps.core.viewsets import UmsModelViewSet
from apps.masters.models import (
    AcademicBatch,
    BoardOfStudies,
    Department,
    EligibilityHead,
    Faculty,
    InputType,
    IntakeQuota,
)
from apps.masters.serializers import (
    AcademicBatchSerializer,
    BoardOfStudiesSerializer,
    DepartmentSerializer,
    EligibilityHeadSerializer,
    FacultySerializer,
    InputTypeSerializer,
    IntakeQuotaSerializer,
)


class AcademicBatchViewSet(UmsModelViewSet):
    queryset = AcademicBatch.objects.all()
    serializer_class = AcademicBatchSerializer
    search_fields = ("name",)
    ordering_fields = ("id", "name", "start_date", "end_date", "created_at", "updated_at")


class FacultyViewSet(UmsModelViewSet):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    search_fields = ("name", "code", "short_name", "degree_code")
    ordering_fields = ("id", "name", "code", "created_at", "updated_at")


class BoardOfStudiesViewSet(UmsModelViewSet):
    queryset = BoardOfStudies.objects.select_related("faculty").all()
    serializer_class = BoardOfStudiesSerializer
    filterset_fields = ("faculty_id",)
    search_fields = ("name", "bos_chair", "faculty__name")
    ordering_fields = ("id", "name", "created_at", "updated_at")


class DepartmentViewSet(UmsModelViewSet):
    queryset = Department.objects.select_related("faculty").all()
    serializer_class = DepartmentSerializer
    filterset_fields = ("faculty_id", "is_academic_department", "is_university")
    search_fields = ("name", "code", "faculty__name")
    ordering_fields = ("id", "name", "code", "created_at", "updated_at")


class EligibilityHeadViewSet(UmsModelViewSet):
    queryset = EligibilityHead.objects.all()
    serializer_class = EligibilityHeadSerializer
    search_fields = ("name",)
    ordering_fields = ("id", "name", "created_at", "updated_at")


class IntakeQuotaViewSet(UmsModelViewSet):
    queryset = IntakeQuota.objects.all()
    serializer_class = IntakeQuotaSerializer
    search_fields = ("name", "code")
    ordering_fields = ("id", "name", "code", "percentage", "created_at", "updated_at")


class InputTypeViewSet(UmsModelViewSet):
    queryset = InputType.objects.all()
    serializer_class = InputTypeSerializer
    filterset_fields = ("is_choice", "is_multiple_selection")
    search_fields = ("name", "short_code")
    ordering_fields = ("id", "name", "short_code", "created_at", "updated_at")
