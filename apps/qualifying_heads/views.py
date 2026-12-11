from django.http import HttpResponse
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.viewsets import UmsModelViewSet
from apps.qualifying_heads.models import QualifyingHead, QualifyingHeadTemplate
from apps.qualifying_heads.serializers import (
    QualifyingHeadSerializer,
    QualifyingHeadTemplateSerializer,
)
from apps.qualifying_heads.services import (
    export_qualifying_heads_xlsx,
    import_qualifying_heads_file,
)


class QualifyingHeadViewSet(UmsModelViewSet):
    """CRUD API for Qualifying Head with choice, visibility, and file upload support."""

    queryset = (
        QualifyingHead.objects.select_related("input_type")
        .prefetch_related("choices", "visible_head_on_true", "visible_head_on_false")
        .all()
    )
    serializer_class = QualifyingHeadSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    search_fields = ("name", "label", "description", "note_for_students")
    ordering_fields = (
        "id",
        "name",
        "label",
        "preference_no",
        "is_approved",
        "created_at",
        "updated_at",
    )


class QualifyingHeadExportView(APIView):
    """Export Qualifying Heads as an Excel (.xlsx) spreadsheet."""

    def get(self, request):
        qs = QualifyingHead.objects.all()
        content = export_qualifying_heads_xlsx(qs)
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="qualifying-heads.xlsx"'
        return response


class QualifyingHeadImportView(APIView):
    """Bulk import Qualifying Heads from an uploaded .xlsx or .csv file."""

    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response(
                {"detail": "No file uploaded. Provide 'file' in multipart form-data."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        summary = import_qualifying_heads_file(upload, user=request.user)
        return Response(summary, status=status.HTTP_200_OK)


class QualifyingHeadTemplateViewSet(UmsModelViewSet):
    """CRUD API for Qualifying Head Template."""

    queryset = (
        QualifyingHeadTemplate.objects.prefetch_related("qualifying_heads", "eligibility_heads")
        .all()
    )
    serializer_class = QualifyingHeadTemplateSerializer
    filterset_fields = ("is_employer", "is_eligibility_dependent")
    search_fields = ("name",)
    ordering_fields = (
        "id",
        "name",
        "display_preference_no",
        "is_approved",
        "created_at",
        "updated_at",
    )
