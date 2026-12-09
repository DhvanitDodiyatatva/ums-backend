from datetime import date
from django.core.management.base import BaseCommand

from apps.masters.models import (
    AcademicBatch,
    BoardOfStudies,
    Department,
    EligibilityHead,
    Faculty,
    InputType,
    IntakeQuota,
)

INPUT_TYPES = [
    ("Multiple File Upload", "MFUD", True, False),
    ("File Upload", "FUD", False, False),
    ("Month & Year Input", "YM", False, False),
    ("Year Input Field", "YF", False, False),
    ("Text Area Input", "TA", False, False),
    ("Time Field", "TM", False, False),
    ("Date Field", "DT", False, False),
    ("CheckBox Field", "CB", False, False),
    ("Text Field", "TF", False, False),
    ("Integer (Number) Input", "IN", False, False),
    ("Multi Select DropDown", "MS", True, True),
    ("Float (Decimal) Input", "FL", False, False),
    ("Single Select DropDown", "SS", False, True),
]


class Command(BaseCommand):
    """Idempotently seed standard InputTypes and sample supporting master records."""

    help = "Seed InputTypes and sample UMS supporting master records."

    def handle(self, *args, **options):
        for name, short_code, is_multi, is_choice in INPUT_TYPES:
            InputType.objects.get_or_create(
                short_code=short_code,
                defaults={
                    "name": name,
                    "is_multiple_selection": is_multi,
                    "is_choice": is_choice,
                    "is_approved": True,
                },
            )

        batches = [
            ("2023-24 Batch", date(2023, 6, 1), date(2024, 5, 31)),
            ("2024-25 Batch", date(2024, 6, 1), date(2025, 5, 31)),
            ("2025-26 Batch", date(2025, 6, 1), date(2026, 5, 31)),
            ("2026-27 Batch", date(2026, 6, 1), date(2027, 5, 31)),
        ]
        for name, start, end in batches:
            AcademicBatch.objects.get_or_create(
                name=name,
                defaults={"start_date": start, "end_date": end, "is_approved": True},
            )

        eng_faculty, _ = Faculty.objects.get_or_create(
            code="FET",
            defaults={
                "name": "Faculty of Engineering and Technology",
                "short_name": "FET",
                "degree_code": "BE",
                "degree_sequence_number": 1,
                "is_approved": True,
            },
        )
        sci_faculty, _ = Faculty.objects.get_or_create(
            code="FST",
            defaults={
                "name": "Faculty of Science",
                "short_name": "FST",
                "degree_code": "BSC",
                "degree_sequence_number": 2,
                "is_approved": True,
            },
        )

        BoardOfStudies.objects.get_or_create(
            name="BOS Computer Engineering",
            defaults={
                "faculty": eng_faculty,
                "description": "Board of Studies for Computer & IT programs",
                "bos_chair": "Dr. A. Patel",
                "is_approved": True,
            },
        )
        BoardOfStudies.objects.get_or_create(
            name="BOS Biotechnology",
            defaults={
                "faculty": sci_faculty,
                "description": "Board of Studies for Life Sciences & Biotech",
                "bos_chair": "Dr. S. Mehta",
                "is_approved": True,
            },
        )

        Department.objects.get_or_create(
            name="Computer Engineering",
            defaults={
                "code": "CE",
                "faculty": eng_faculty,
                "is_academic_department": True,
                "is_university": True,
                "is_approved": True,
            },
        )
        Department.objects.get_or_create(
            name="Biotechnology",
            defaults={
                "code": "BT",
                "faculty": sci_faculty,
                "is_academic_department": True,
                "is_university": True,
                "is_approved": True,
            },
        )

        for eh_name in ["12th Science (PCM)", "Bachelor Degree", "Master Degree", "Diploma Engineering"]:
            EligibilityHead.objects.get_or_create(name=eh_name, defaults={"is_approved": True})

        for q_name, q_code, pct in [("General / Open", "GEN", 50.00), ("Management Quota", "MGMT", 25.00), ("NRI Quota", "NRI", 15.00)]:
            IntakeQuota.objects.get_or_create(
                name=q_name,
                defaults={"code": q_code, "percentage": pct, "is_approved": True},
            )

        self.stdout.write(self.style.SUCCESS("Successfully seeded UMS supporting masters."))
