from django.urls import re_path

from apps.core.routing import ums_crud_urls
from apps.programs.views import (
    ProgramExportView,
    ProgramImportView,
    ProgramLevelViewSet,
    ProgramTypeViewSet,
    ProgramViewSet,
)

urlpatterns = [
    *ums_crud_urls("university/api/v1/program_level", ProgramLevelViewSet, "program-level"),
    *ums_crud_urls("university/api/v1/program_type", ProgramTypeViewSet, "program-type"),
    *ums_crud_urls("university/api/v1/program", ProgramViewSet, "program"),
    re_path(
        r"^university/api/v1/program/export/?$",
        ProgramExportView.as_view(),
        name="program-export",
    ),
    re_path(
        r"^university/api/v1/program/import/?$",
        ProgramImportView.as_view(),
        name="program-import",
    ),
]
