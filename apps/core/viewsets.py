from django.db import models
from rest_framework import status, viewsets
from rest_framework.response import Response


class UmsModelViewSet(viewsets.ModelViewSet):
    """Shared base ViewSet handling soft deletes, audit tracking, and is_approved filtering."""

    def get_queryset(self):
        queryset = super().get_queryset()
        is_approved_param = self.request.query_params.get("is_approved")

        if self.action == "list":
            if is_approved_param == "all":
                return queryset
            if is_approved_param in ("false", "0", "False"):
                return queryset.filter(is_approved=False)
            return queryset.filter(is_approved=True)
        return queryset

    def perform_create(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(created_by=user, updated_by=user)

    def perform_update(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(updated_by=user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({"results": serializer.data})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            instance.soft_delete(user=request.user)
        except models.ProtectedError:
            return Response(
                {"detail": "Cannot delete record because it is referenced by other records."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"message": "Deleted successfully."}, status=status.HTTP_200_OK)
