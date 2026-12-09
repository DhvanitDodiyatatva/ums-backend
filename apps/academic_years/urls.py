from apps.academic_years.views import AcademicYearViewSet
from apps.core.routing import ums_crud_urls

urlpatterns = [
    *ums_crud_urls("university/api/v1/academicyear", AcademicYearViewSet, "academic-year"),
]
