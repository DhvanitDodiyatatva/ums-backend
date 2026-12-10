from django.db import models
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.response import Response

from apps.core.crypto import decrypt_id


class UmsModelViewSet(viewsets.ModelViewSet):
    """Shared base ViewSet handling encrypted URL IDs, soft deletes, audit tracking, and is_approved filtering."""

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

    def get_object(self):
        queryset = self.filter_queryset(self.get_queryset())
        lookup_url_kwarg = self.lookup_url_kwarg or self.lookup_field
        raw_token = self.kwargs.get(lookup_url_kwarg)
        model_label = queryset.model._meta.label_lower

        pk = decrypt_id(model_label, str(raw_token or ""))
        if pk is None:
            raise Http404("Invalid or tampered record identifier.")

        obj = get_object_or_404(queryset, pk=pk)
        self.check_object_permissions(self.request, obj)
        return obj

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
