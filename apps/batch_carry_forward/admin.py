from django.contrib import admin

from apps.batch_carry_forward.models import BatchCarryForwardLog


@admin.register(BatchCarryForwardLog)
class BatchCarryForwardLogAdmin(admin.ModelAdmin):
    list_display = (
        "from_academic_batch",
        "to_academic_batch",
        "is_mapped_course_carried_forward",
        "programs_carried_count",
        "offerings_carried_count",
        "created_at",
    )
