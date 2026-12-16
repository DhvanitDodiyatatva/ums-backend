from django.http import HttpResponse
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.viewsets import UmsModelViewSet
from apps.programs.models import Program, ProgramLevel, ProgramType
from apps.programs.serializers import (
    ProgramBasicSerializer,
    ProgramLevelSerializer,
    ProgramSerializer,
    ProgramTypeSerializer,
)
from apps.programs.services import export_programs_xlsx, import_programs_file


class ProgramLevelViewSet(UmsModelViewSet):
    queryset = ProgramLevel.objects.all()
    serializer_class = ProgramLevelSerializer
    search_fields = ("name", "enrollment_level_code")
    ordering_fields = ("id", "name", "display_order", "is_phd", "is_approved", "created_at", "updated_at")


class ProgramTypeViewSet(UmsModelViewSet):
    queryset = ProgramType.objects.select_related("program_level").all()
    serializer_class = ProgramTypeSerializer
    filterset_fields = ("program_level_id", "is_phd", "is_merit_based")
    search_fields = ("name", "program_level__name")
    ordering_fields = (
        "id",
        "name",
        "program_level__name",
        "is_phd",
        "is_approved",
        "created_at",
        "updated_at",
    )


class ProgramViewSet(UmsModelViewSet):
    queryset = (
        Program.objects.select_related(
            "faculty", "department", "program_level", "program_type", "intake_quota"
        )
        .prefetch_related(
            "eligibility_heads",
            "qualifying_head_templates",
            "specializations",
            "exit_levels",
            "academic_batches__academic_batch",
        )
        .all()
    )
    serializer_class = ProgramSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    filterset_fields = ("faculty_id", "department_id", "program_level_id", "program_type_id")
    search_fields = ("name", "code", "short_name", "faculty__name", "department__name")
    ordering_fields = (
        "id",
        "name",
        "code",
        "short_name",
        "faculty__name",
        "no_of_years",
        "is_approved",
        "created_at",
        "updated_at",
    )

    def get_serializer_class(self):
        if self.action == "list" and self.request.query_params.get("fields") == "basic":
            return ProgramBasicSerializer
        return ProgramSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        batch_id = self.request.query_params.get("academic_batch_id")
        if batch_id:
            qs = qs.filter(academic_batches__academic_batch_id=batch_id).distinct()
        return qs


class ProgramExportView(APIView):
    def get(self, request):
        content = export_programs_xlsx(Program.objects.all())
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="programs.xlsx"'
        return response


class ProgramImportView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(import_programs_file(upload, user=request.user), status=status.HTTP_200_OK)
