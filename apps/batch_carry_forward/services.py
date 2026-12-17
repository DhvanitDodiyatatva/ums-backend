from django.db import transaction

from apps.batch_carry_forward.models import BatchCarryForwardLog
from apps.courses.models import CourseOffering
from apps.masters.models import AcademicBatch
from apps.programs.models import ProgramAcademicBatch


@transaction.atomic
def execute_batch_carry_forward(
    *,
    from_batch: AcademicBatch,
    to_batch: AcademicBatch,
    program_ids: list[int],
    is_mapped_course_carried_forward: bool,
    user=None,
) -> dict:
    """Atomically carry selected Programs and optional CourseOfferings to target batch."""
    unique_program_ids = list(dict.fromkeys(program_ids))
    programs_carried = 0
    programs_skipped = 0
    offerings_carried = 0
    offerings_skipped = 0

    for pid in unique_program_ids:
        _, created = ProgramAcademicBatch.objects.get_or_create(
            program_id=pid,
            academic_batch=to_batch,
            defaults={"created_by": user, "updated_by": user},
        )
        if created:
            programs_carried += 1
        else:
            programs_skipped += 1

    if is_mapped_course_carried_forward:
        source_offerings = CourseOffering.objects.select_related(
            "course", "program", "course_group_policy"
        ).filter(academic_batch=from_batch, program_id__in=unique_program_ids)

        for src in source_offerings:
            exists = CourseOffering.objects.filter(
                academic_batch=to_batch,
                program_id=src.program_id,
                course_id=src.course_id,
                term_number=src.term_number,
            ).exists()
            if exists:
                offerings_skipped += 1
                continue

            CourseOffering.objects.create(
                academic_batch=to_batch,
                course=src.course,
                program=src.program,
                program_name=src.program_name,
                program_code=src.program_code,
                program_level_name=src.program_level_name,
                term_number=src.term_number,
                term_name=src.term_name,
                is_core=src.is_core,
                is_elective=src.is_elective,
                is_open_elective=src.is_open_elective,
                is_university_elective=src.is_university_elective,
                course_group_policy=src.course_group_policy,
                is_approved=src.is_approved,
                created_by=user,
                updated_by=user,
            )
            offerings_carried += 1

    log = BatchCarryForwardLog.objects.create(
        from_academic_batch=from_batch,
        to_academic_batch=to_batch,
        is_mapped_course_carried_forward=is_mapped_course_carried_forward,
        program_ids_json=unique_program_ids,
        programs_carried_count=programs_carried,
        programs_skipped_count=programs_skipped,
        offerings_carried_count=offerings_carried,
        offerings_skipped_count=offerings_skipped,
        executed_by=user if user and getattr(user, "is_authenticated", False) else None,
        created_by=user if user and getattr(user, "is_authenticated", False) else None,
        updated_by=user if user and getattr(user, "is_authenticated", False) else None,
    )

    return {
        "from_academic_batch": from_batch.name,
        "to_academic_batch": to_batch.name,
        "is_mapped_course_carried_forward": is_mapped_course_carried_forward,
        "programs_carried_count": programs_carried,
        "programs_skipped_count": programs_skipped,
        "offerings_carried_count": offerings_carried,
        "offerings_skipped_count": offerings_skipped,
        "log_id": log.pk,
    }
