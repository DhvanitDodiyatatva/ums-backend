from rest_framework.pagination import LimitOffsetPagination
from rest_framework.response import Response


class UmsLimitOffsetPagination(LimitOffsetPagination):
    """Pagination matching UMS `?limit=&offset=` queries with optional unpaginated mode."""

    default_limit = 10
    max_limit = 500

    def paginate_queryset(self, queryset, request, view=None):
        if request.query_params.get("all") == "true" or (
            "limit" not in request.query_params and "offset" not in request.query_params
        ):
            self._unpaginated = True
            self._total_count = queryset.count()
            return list(queryset)
        self._unpaginated = False
        return super().paginate_queryset(queryset, request, view)

    def get_paginated_response(self, data):
        if getattr(self, "_unpaginated", False):
            return Response(
                {
                    "count": self._total_count,
                    "next": None,
                    "previous": None,
                    "results": data,
                }
            )
        return Response(
            {
                "count": self.count,
                "next": self.get_next_link(),
                "previous": self.get_previous_link(),
                "results": data,
            }
        )
