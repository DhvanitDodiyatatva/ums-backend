from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.batch_carry_forward.models import BatchCarryForwardLog
from apps.batch_carry_forward.serializers import (
    BatchCarryForwardLogSerializer,
    BatchCarryForwardSubmitSerializer,
)
from apps.batch_carry_forward.services import execute_batch_carry_forward


class BatchCarryForwardSubmitView(APIView):
    """Execute transactional Academic Batch Carry Forward."""

    @extend_schema(request=BatchCarryForwardSubmitSerializer)
    def post(self, request):
        serializer = BatchCarryForwardSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        summary = execute_batch_carry_forward(
            from_batch=data["from_batch"],
            to_batch=data["to_batch"],
            program_ids=data["program_ids"],
            is_mapped_course_carried_forward=data["is_mapped_course_carried_forward"],
            user=request.user,
        )
        return Response(summary, status=status.HTTP_200_OK)


class BatchCarryForwardHistoryView(generics.ListAPIView):
    """List Academic Batch Carry Forward execution audit logs."""

    queryset = BatchCarryForwardLog.objects.select_related(
        "from_academic_batch", "to_academic_batch", "executed_by"
    ).all()
    serializer_class = BatchCarryForwardLogSerializer
    search_fields = ("from_academic_batch__name", "to_academic_batch__name")
    ordering_fields = (
        "id",
        "from_academic_batch__name",
        "to_academic_batch__name",
        "programs_carried_count",
        "offerings_carried_count",
        "created_at",
    )
