from django.contrib import admin

from apps.programs.models import (
    Program,
    ProgramAcademicBatch,
    ProgramExitLevel,
    ProgramLevel,
    ProgramSpecialization,
    ProgramType,
)


@admin.register(ProgramLevel)
class ProgramLevelAdmin(admin.ModelAdmin):
    list_display = ("name", "enrollment_level_code", "display_order", "is_phd", "is_approved")
    search_fields = ("name", "enrollment_level_code")


@admin.register(ProgramType)
class ProgramTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "program_level", "is_merit_based", "is_phd", "is_approved")
    search_fields = ("name", "program_level__name")


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "short_name", "faculty", "program_level", "program_type", "is_approved")
    search_fields = ("name", "code", "short_name")


admin.site.register(ProgramSpecialization)
admin.site.register(ProgramExitLevel)
admin.site.register(ProgramAcademicBatch)
