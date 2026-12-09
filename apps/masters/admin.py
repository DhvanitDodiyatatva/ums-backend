from django.contrib import admin

from apps.masters.models import (
    AcademicBatch,
    BoardOfStudies,
    Department,
    EligibilityHead,
    Faculty,
    InputType,
    IntakeQuota,
)


@admin.register(AcademicBatch)
class AcademicBatchAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "is_approved", "is_deleted")
    search_fields = ("name",)


@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "short_name", "degree_code", "is_approved")
    search_fields = ("name", "code", "short_name")


@admin.register(BoardOfStudies)
class BoardOfStudiesAdmin(admin.ModelAdmin):
    list_display = ("name", "faculty", "bos_chair", "is_approved")
    search_fields = ("name", "bos_chair")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "faculty", "is_academic_department", "is_university", "is_approved")
    search_fields = ("name", "code")


@admin.register(EligibilityHead)
class EligibilityHeadAdmin(admin.ModelAdmin):
    list_display = ("name", "is_approved")
    search_fields = ("name",)


@admin.register(IntakeQuota)
class IntakeQuotaAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "percentage", "is_approved")
    search_fields = ("name", "code")


@admin.register(InputType)
class InputTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "short_code", "is_multiple_selection", "is_choice", "is_approved")
    search_fields = ("name", "short_code")
