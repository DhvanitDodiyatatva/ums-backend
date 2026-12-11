from django.contrib import admin

from apps.qualifying_heads.models import (
    QualifyingHead,
    QualifyingHeadChoice,
    QualifyingHeadTemplate,
)


@admin.register(QualifyingHead)
class QualifyingHeadAdmin(admin.ModelAdmin):
    list_display = ("name", "label", "input_type", "preference_no", "is_approved", "is_deleted")
    search_fields = ("name", "label")


@admin.register(QualifyingHeadChoice)
class QualifyingHeadChoiceAdmin(admin.ModelAdmin):
    list_display = ("name", "qualifying_head", "is_approved")
    search_fields = ("name",)


@admin.register(QualifyingHeadTemplate)
class QualifyingHeadTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "display_preference_no", "is_eligibility_dependent", "is_employer", "is_approved")
    search_fields = ("name",)
