from django.urls import re_path

from apps.core.routing import ums_crud_urls
from apps.qualifying_heads.views import (
    QualifyingHeadExportView,
    QualifyingHeadImportView,
    QualifyingHeadTemplateViewSet,
    QualifyingHeadViewSet,
)

urlpatterns = [
    *ums_crud_urls("university/api/v1/qualifying_head", QualifyingHeadViewSet, "qualifying-head"),
    re_path(
        r"^university/api/v1/qualifying_head/export/?$",
        QualifyingHeadExportView.as_view(),
        name="qualifying-head-export",
    ),
    re_path(
        r"^university/api/v1/qualifying_head/import/?$",
        QualifyingHeadImportView.as_view(),
        name="qualifying-head-import",
    ),
    *ums_crud_urls(
        "university/api/v1/qualifying_head_template",
        QualifyingHeadTemplateViewSet,
        "qualifying-head-template",
    ),
]
