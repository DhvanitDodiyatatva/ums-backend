from django.contrib import admin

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


@admin.register(CourseGroup)
class CourseGroupAdmin(admin.ModelAdmin):
    list_display = ("name", "is_approved", "proposed_status", "created_at")
    search_fields = ("name",)


@admin.register(CourseGroupPolicy)
class CourseGroupPolicyAdmin(admin.ModelAdmin):
    list_display = ("name", "course_group", "min_courses", "max_courses", "is_approved")
    search_fields = ("name", "course_group__name")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "faculty", "bos", "is_approved", "proposed_status")
    search_fields = ("name", "code", "short_name")


admin.site.register(CourseEvaluationMatrix)
admin.site.register(CourseSyllabusDetail)
admin.site.register(CoursePracticalTutorialDetail)
admin.site.register(CourseReferenceBook)
admin.site.register(CourseSupplementaryLearningMaterial)
admin.site.register(CourseOutcome)
admin.site.register(CourseOffering)
