from django.contrib import admin

from apps.academic_years.models import AcademicYear


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date", "is_deleted", "created_at", "updated_at")
    search_fields = ("name",)
