from django.db import transaction
from django.db.models import Q
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.crypto import decrypt_id
from apps.core.viewsets import UmsModelViewSet
from apps.courses.models import (
    Course,
    CourseEvaluationMatrix,
    CourseGroup,
    CourseGroupPolicy,
    CourseOffering,
    CourseOutcome,
    CoursePracticalTutorialDetail,
    CourseReferenceBook,
    CourseSyllabusDetail,
    CourseSupplementaryLearningMaterial,
)
from apps.courses.serializers import (
    CourseEvaluationMatrixSerializer,
    CourseGroupPolicySerializer,
    CourseGroupSerializer,
    CourseOfferingSerializer,
    CourseOutcomeSerializer,
    CoursePracticalTutorialDetailSerializer,
    CourseReferenceBookSerializer,
    CourseSerializer,
    CourseSupplementaryMaterialSerializer,
    CourseSyllabusDetailSerializer,
)
from apps.courses.services import (
    export_course_groups_xlsx,
    export_courses_xlsx,
    import_course_groups_file,
    import_courses_file,
)


def _resolve_course(raw_id: str | None) -> Course:
    pk = decrypt_id("courses.course", str(raw_id or ""))
    if pk is None:
        raise Http404("Invalid or tampered course identifier.")
    return get_object_or_404(Course, pk=pk)


class CourseGroupViewSet(UmsModelViewSet):
    queryset = CourseGroup.objects.all()
    serializer_class = CourseGroupSerializer
    search_fields = ("name", "proposed_status")
    ordering_fields = ("id", "name", "is_approved", "proposed_status", "created_at", "updated_at")


class CourseGroupExportView(APIView):
    def get(self, request):
        content = export_course_groups_xlsx(CourseGroup.objects.all())
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="course-groups.xlsx"'
        return response


class CourseGroupImportView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(import_course_groups_file(upload, user=request.user), status=status.HTTP_200_OK)


class CourseGroupPolicyViewSet(UmsModelViewSet):
    queryset = CourseGroupPolicy.objects.select_related("course_group").all()
    serializer_class = CourseGroupPolicySerializer
    filterset_fields = ("course_group_id",)
    search_fields = ("name", "course_group__name", "proposed_status")
    ordering_fields = (
        "id",
        "name",
        "course_group__name",
        "min_courses",
        "max_courses",
        "is_approved",
        "proposed_status",
        "created_at",
        "updated_at",
    )


class CourseViewSet(UmsModelViewSet):
    queryset = (
        Course.objects.select_related("faculty", "bos")
        .prefetch_related("evaluation_matrix")
        .all()
    )
    serializer_class = CourseSerializer
    parser_classes = (MultiPartParser, FormParser, JSONParser)
    filterset_fields = ("faculty_id", "bos_id")
    search_fields = ("name", "code", "short_name", "display_code")
    ordering_fields = (
        "id",
        "name",
        "code",
        "is_approved",
        "proposed_status",
        "created_at",
        "updated_at",
    )


class CourseExportView(APIView):
    def get(self, request):
        content = export_courses_xlsx(Course.objects.all())
        response = HttpResponse(
            content,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="courses.xlsx"'
        return response


class CourseImportView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "No file uploaded."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(import_courses_file(upload, user=request.user), status=status.HTTP_200_OK)


class CourseEvaluationMatrixViewSet(UmsModelViewSet):
    queryset = CourseEvaluationMatrix.objects.select_related("course").all()
    serializer_class = CourseEvaluationMatrixSerializer

    def list_by_course(self, request, course_pk: str):
        course = _resolve_course(course_pk)
        items = CourseEvaluationMatrix.objects.filter(course=course)
        serializer = self.get_serializer(items, many=True)
        return Response({"results": serializer.data})

    def create(self, request, *args, **kwargs):
        data = request.data.copy()
        if "course_encrypted_id" in data and "course" not in data:
            course = _resolve_course(str(data.pop("course_encrypted_id")))
            data["course"] = course.pk
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class _BaseCourseSubTabView(APIView):
    """Shared GET/POST handler for repeatable Course sub-tab lists."""

    model_cls = None
    serializer_cls = None

    def get(self, request):
        course = _resolve_course(request.query_params.get("course_id"))
        qs = self.model_cls.objects.filter(course=course)
        return Response({"results": self.serializer_cls(qs, many=True).data})


class CourseSyllabusDetailView(_BaseCourseSubTabView):
    model_cls = CourseSyllabusDetail
    serializer_cls = CourseSyllabusDetailSerializer

    @transaction.atomic
    def post(self, request):
        course = _resolve_course(request.data.get("course_id"))
        items = request.data.get("items", [])
        if not isinstance(items, list):
            return Response({"detail": "items must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        keep_ids: list[int] = []
        for idx, item in enumerate(items, start=1):
            content = str(item.get("content", "")).strip()
            if not content:
                return Response(
                    {"detail": f"Chapter {idx}: content is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            try:
                hours = float(item.get("content_hours", 0))
            except (TypeError, ValueError):
                return Response(
                    {"detail": f"Chapter {idx}: content_hours must be numeric."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            item_id = item.get("id")
            if item_id:
                obj = CourseSyllabusDetail.objects.filter(pk=item_id, course=course).first()
                if obj:
                    obj.content = content
                    obj.content_hours = hours
                    obj.order = idx
                    obj.updated_by = request.user
                    obj.save()
                    keep_ids.append(obj.pk)
                    continue

            created = CourseSyllabusDetail.objects.create(
                course=course,
                content=content,
                content_hours=hours,
                order=idx,
                created_by=request.user,
                updated_by=request.user,
            )
            keep_ids.append(created.pk)

        for orphan in CourseSyllabusDetail.objects.filter(course=course).exclude(pk__in=keep_ids):
            orphan.soft_delete(user=request.user)

        qs = CourseSyllabusDetail.objects.filter(course=course)
        return Response({"results": CourseSyllabusDetailSerializer(qs, many=True).data})


class CoursePracticalTutorialDetailView(_BaseCourseSubTabView):
    model_cls = CoursePracticalTutorialDetail
    serializer_cls = CoursePracticalTutorialDetailSerializer

    @transaction.atomic
    def post(self, request):
        course = _resolve_course(request.data.get("course_id"))
        items = request.data.get("items", [])
        if not isinstance(items, list):
            return Response({"detail": "items must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        keep_ids: list[int] = []
        for idx, item in enumerate(items, start=1):
            content = str(item.get("content", "")).strip()
            if not content:
                return Response(
                    {"detail": f"Practical/Tutorial {idx}: content is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            raw_hours = item.get("content_hours")
            hours = None
            if raw_hours not in (None, ""):
                try:
                    hours = float(raw_hours)
                except (TypeError, ValueError):
                    return Response(
                        {"detail": f"Practical/Tutorial {idx}: invalid content_hours."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            item_id = item.get("id")
            if item_id:
                obj = CoursePracticalTutorialDetail.objects.filter(pk=item_id, course=course).first()
                if obj:
                    obj.content = content
                    obj.content_hours = hours
                    obj.order = idx
                    obj.updated_by = request.user
                    obj.save()
                    keep_ids.append(obj.pk)
                    continue

            created = CoursePracticalTutorialDetail.objects.create(
                course=course,
                content=content,
                content_hours=hours,
                order=idx,
                created_by=request.user,
                updated_by=request.user,
            )
            keep_ids.append(created.pk)

        for orphan in CoursePracticalTutorialDetail.objects.filter(course=course).exclude(pk__in=keep_ids):
            orphan.soft_delete(user=request.user)

        qs = CoursePracticalTutorialDetail.objects.filter(course=course)
        return Response({"results": CoursePracticalTutorialDetailSerializer(qs, many=True).data})


class CourseReferenceBookView(_BaseCourseSubTabView):
    model_cls = CourseReferenceBook
    serializer_cls = CourseReferenceBookSerializer

    @transaction.atomic
    def post(self, request):
        course = _resolve_course(request.data.get("course_id"))
        items = request.data.get("items", [])
        if not isinstance(items, list):
            return Response({"detail": "items must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        CourseReferenceBook.objects.filter(course=course).delete()
        to_create = []
        for idx, item in enumerate(items, start=1):
            book_name = str(item.get("book_name", "")).strip()
            if not book_name:
                return Response(
                    {"detail": f"Reference Book {idx}: book_name is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            to_create.append(
                CourseReferenceBook(
                    course=course,
                    book_name=book_name,
                    reference_link=str(item.get("reference_link", "")).strip(),
                    created_by=request.user,
                    updated_by=request.user,
                )
            )
        if to_create:
            CourseReferenceBook.objects.bulk_create(to_create)
        qs = CourseReferenceBook.objects.filter(course=course)
        return Response({"results": CourseReferenceBookSerializer(qs, many=True).data})


class CourseSupplementaryMaterialView(_BaseCourseSubTabView):
    model_cls = CourseSupplementaryLearningMaterial
    serializer_cls = CourseSupplementaryMaterialSerializer

    @transaction.atomic
    def post(self, request):
        course = _resolve_course(request.data.get("course_id"))
        items = request.data.get("items", [])
        if not isinstance(items, list):
            return Response({"detail": "items must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        CourseSupplementaryLearningMaterial.objects.filter(course=course).delete()
        to_create = []
        for idx, item in enumerate(items, start=1):
            name = str(item.get("name", "")).strip()
            if not name:
                return Response(
                    {"detail": f"Material {idx}: name is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            to_create.append(
                CourseSupplementaryLearningMaterial(
                    course=course,
                    name=name,
                    material_link=str(item.get("material_link", "")).strip(),
                    created_by=request.user,
                    updated_by=request.user,
                )
            )
        if to_create:
            CourseSupplementaryLearningMaterial.objects.bulk_create(to_create)
        qs = CourseSupplementaryLearningMaterial.objects.filter(course=course)
        return Response({"results": CourseSupplementaryMaterialSerializer(qs, many=True).data})


class CourseOutcomeView(_BaseCourseSubTabView):
    model_cls = CourseOutcome
    serializer_cls = CourseOutcomeSerializer

    def get(self, request):
        course = _resolve_course(request.query_params.get("course_id"))
        qs = CourseOutcome.objects.filter(course=course).prefetch_related(
            "syllabus_details", "practical_tutorials"
        )
        return Response({"results": CourseOutcomeSerializer(qs, many=True).data})

    @transaction.atomic
    def post(self, request):
        course = _resolve_course(request.data.get("course_id"))
        items = request.data.get("items", [])
        if not isinstance(items, list):
            return Response({"detail": "items must be a list."}, status=status.HTTP_400_BAD_REQUEST)

        CourseOutcome.objects.filter(course=course).delete()
        for idx, item in enumerate(items, start=1):
            statement = str(item.get("statement", "")).strip()
            if not statement:
                return Response(
                    {"detail": f"Course Outcome {idx}: statement is required."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            try:
                weightage = float(item.get("weightage", 0))
            except (TypeError, ValueError):
                return Response(
                    {"detail": f"Course Outcome {idx}: weightage must be numeric."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            outcome = CourseOutcome.objects.create(
                course=course,
                statement=statement,
                weightage=weightage,
                created_by=request.user,
                updated_by=request.user,
            )
            syl_ids = item.get("syllabus_detail_ids", []) or []
            prac_ids = item.get("practical_tutorial_ids", []) or []
            if syl_ids:
                outcome.syllabus_details.set(
                    CourseSyllabusDetail.objects.filter(course=course, pk__in=syl_ids)
                )
            if prac_ids:
                outcome.practical_tutorials.set(
                    CoursePracticalTutorialDetail.objects.filter(course=course, pk__in=prac_ids)
                )

        qs = CourseOutcome.objects.filter(course=course).prefetch_related(
            "syllabus_details", "practical_tutorials"
        )
        return Response({"results": CourseOutcomeSerializer(qs, many=True).data})


class CourseOfferingsView(APIView):
    """Return paginated CourseOfferings for the View Course Offerings modal."""

    def get(self, request, course_pk: str):
        course = _resolve_course(course_pk)
        qs = CourseOffering.objects.select_related(
            "academic_batch", "course_group_policy", "program", "program__program_level"
        ).filter(course=course)

        search = (request.query_params.get("search") or "").strip()
        if search:
            qs = qs.filter(
                Q(program_name__icontains=search)
                | Q(program_code__icontains=search)
                | Q(program__name__icontains=search)
                | Q(program__code__icontains=search)
                | Q(term_name__icontains=search)
                | Q(academic_batch__name__icontains=search)
            )

        total = qs.count()
        try:
            limit = max(1, min(500, int(request.query_params.get("limit", 10))))
            offset = max(0, int(request.query_params.get("offset", 0)))
        except ValueError:
            limit, offset = 10, 0

        sliced = qs[offset : offset + limit]
        return Response(
            {
                "results": {
                    "course_name": course.name,
                    "course_code": course.code,
                    "count": total,
                    "offerings": CourseOfferingSerializer(sliced, many=True).data,
                }
            }
        )
