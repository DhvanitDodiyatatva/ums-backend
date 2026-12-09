from apps.core.routing import ums_crud_urls
from apps.masters.views import (
    AcademicBatchViewSet,
    BoardOfStudiesViewSet,
    DepartmentViewSet,
    EligibilityHeadViewSet,
    FacultyViewSet,
    InputTypeViewSet,
    IntakeQuotaViewSet,
)

urlpatterns = [
    *ums_crud_urls("university/api/v1/academic_batch", AcademicBatchViewSet, "academic-batch"),
    *ums_crud_urls("university/api/v1/faculty", FacultyViewSet, "faculty"),
    *ums_crud_urls("university/api/v1/bos", BoardOfStudiesViewSet, "bos"),
    *ums_crud_urls("university/api/v1/department", DepartmentViewSet, "department"),
    *ums_crud_urls("hrms/api/v1/operational_department", DepartmentViewSet, "operational-department"),
    *ums_crud_urls("university/api/v1/eligibility_head", EligibilityHeadViewSet, "eligibility-head"),
    *ums_crud_urls("university/api/v1/intake_quota", IntakeQuotaViewSet, "intake-quota"),
    *ums_crud_urls("university/api/v1/input_type", InputTypeViewSet, "input-type"),
]
