from django.urls import re_path

from apps.core.routing import ums_crud_urls
from apps.courses.views import (
    CourseEvaluationMatrixViewSet,
    CourseExportView,
    CourseGroupExportView,
    CourseGroupImportView,
    CourseGroupPolicyViewSet,
    CourseGroupViewSet,
    CourseImportView,
    CourseOfferingsView,
    CourseOutcomeView,
    CoursePracticalTutorialDetailView,
    CourseReferenceBookView,
    CourseSupplementaryMaterialView,
    CourseSyllabusDetailView,
    CourseViewSet,
)

urlpatterns = [
    *ums_crud_urls("university/api/v1/course_group", CourseGroupViewSet, "course-group"),
    re_path(
        r"^university/api/v1/course_group/export/?$",
        CourseGroupExportView.as_view(),
        name="course-group-export",
    ),
    re_path(
        r"^university/api/v1/course_group/import/?$",
        CourseGroupImportView.as_view(),
        name="course-group-import",
    ),
    *ums_crud_urls(
        "university/api/v1/course_group_policy",
        CourseGroupPolicyViewSet,
        "course-group-policy",
    ),
    *ums_crud_urls("university/api/v1/course", CourseViewSet, "course"),
    re_path(
        r"^university/api/v1/course/export/?$",
        CourseExportView.as_view(),
        name="course-export",
    ),
    re_path(
        r"^university/api/v1/course/import/?$",
        CourseImportView.as_view(),
        name="course-import",
    ),
    re_path(
        r"^university/api/v1/course_eval_matrix/view/(?P<course_pk>[^/]+)/?$",
        CourseEvaluationMatrixViewSet.as_view({"get": "list_by_course"}),
        name="course-eval-matrix-by-course",
    ),
    re_path(
        r"^university/api/v1/course_eval_matrix/create/?$",
        CourseEvaluationMatrixViewSet.as_view({"post": "create"}),
        name="course-eval-matrix-create",
    ),
    re_path(
        r"^university/api/v1/course_eval_matrix/update/(?P<pk>[^/]+)/?$",
        CourseEvaluationMatrixViewSet.as_view({"put": "update", "patch": "partial_update"}),
        name="course-eval-matrix-update",
    ),
    re_path(
        r"^university/api/v1/course_eval_matrix/delete/(?P<pk>[^/]+)/?$",
        CourseEvaluationMatrixViewSet.as_view({"delete": "destroy"}),
        name="course-eval-matrix-delete",
    ),
    re_path(
        r"^university/api/v1/course_syllabus_detail/(?:view|save)/?$",
        CourseSyllabusDetailView.as_view(),
        name="course-syllabus-detail",
    ),
    re_path(
        r"^university/api/v1/course_practical_tutorial_detail/(?:view|save)/?$",
        CoursePracticalTutorialDetailView.as_view(),
        name="course-practical-tutorial",
    ),
    re_path(
        r"^university/api/v1/course_reference_book/(?:view|save)/?$",
        CourseReferenceBookView.as_view(),
        name="course-reference-book",
    ),
    re_path(
        r"^university/api/v1/course_supplementary_learning_material/(?:view|save)/?$",
        CourseSupplementaryMaterialView.as_view(),
        name="course-supplementary-material",
    ),
    re_path(
        r"^university/api/v1/course_outcome/(?:view|save)/?$",
        CourseOutcomeView.as_view(),
        name="course-outcome",
    ),
    re_path(
        r"^university/api/v1/course_offerings/(?P<course_pk>[^/]+)/?$",
        CourseOfferingsView.as_view(),
        name="course-offerings",
    ),
]
