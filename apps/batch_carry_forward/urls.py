from django.urls import re_path

from apps.batch_carry_forward.views import (
    BatchCarryForwardHistoryView,
    BatchCarryForwardSubmitView,
)

urlpatterns = [
    re_path(
        r"^university/api/v1/academic_batch_carry_forward/submit/?$",
        BatchCarryForwardSubmitView.as_view(),
        name="batch-carry-forward-submit",
    ),
    re_path(
        r"^university/api/v1/academic_batch_carry_forward/history/?$",
        BatchCarryForwardHistoryView.as_view(),
        name="batch-carry-forward-history",
    ),
]
