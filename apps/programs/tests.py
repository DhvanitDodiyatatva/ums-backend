from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from apps.masters.models import (
    AcademicBatch,
    Department,
    EligibilityHead,
    Faculty,
    IntakeQuota,
)
from apps.programs.models import Program, ProgramLevel, ProgramType

User = get_user_model()


class ProgramsApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="progadmin@ums.local",
            username="progadmin",
            full_name="Prog Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)
        call_command("seed_ums_masters")
        self.faculty = Faculty.objects.first()
        self.department = Department.objects.first()
        self.batch = AcademicBatch.objects.first()
        self.elig = EligibilityHead.objects.first()
        self.quota = IntakeQuota.objects.first()

    def test_program_level_and_cascading_type_crud(self):
        lvl_res = self.client.post(
            "/university/api/v1/program_level/create",
            {"name": "Under Graduate", "enrollment_level_code": "UG", "is_approved": True},
            format="json",
        )
        self.assertEqual(lvl_res.status_code, status.HTTP_201_CREATED)
        lvl_id = lvl_res.data["id"]

        type_res = self.client.post(
            "/university/api/v1/program_type/create",
            {"name": "Bachelor of Engineering", "program_level_id": lvl_id, "is_approved": True},
            format="json",
        )
        self.assertEqual(type_res.status_code, status.HTTP_201_CREATED)

        filter_res = self.client.get(f"/university/api/v1/program_type/view?program_level_id={lvl_id}")
        self.assertEqual(filter_res.status_code, status.HTTP_200_OK)
        self.assertEqual(filter_res.data["count"], 1)

    def test_program_6_tabs_validations_and_basic_batch_filter(self):
        ug = ProgramLevel.objects.create(name="Under Graduate", enrollment_level_code="UG")
        pg = ProgramLevel.objects.create(name="Post Graduate", enrollment_level_code="PG")
        be = ProgramType.objects.create(name="B.E.", program_level=ug)
        me = ProgramType.objects.create(name="M.E.", program_level=pg)

        # Mismatched level and type should fail
        bad_res = self.client.post(
            "/university/api/v1/program/create",
            {
                "faculty_id": self.faculty.id,
                "department_id": self.department.id,
                "name": "B.E. Computer Engineering",
                "code": "BE-CE",
                "short_name": "B.E.(CE)",
                "program_level_id": ug.id,
                "program_type_id": me.id,
            },
            format="json",
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Full create with specializations, exit levels, eligibility, quota & batch mapping
        ok_res = self.client.post(
            "/university/api/v1/program/create",
            {
                "faculty_id": self.faculty.id,
                "department_id": self.department.id,
                "name": "B.E. Computer Engineering",
                "code": "BE-CE",
                "short_name": "B.E.(CE)",
                "no_of_years": 4,
                "program_terms": 8,
                "max_program_terms_to_be_carried": 8,
                "program_level_id": ug.id,
                "program_type_id": be.id,
                "eligibility_head_ids": [self.elig.id],
                "is_quota_intake_enabled": True,
                "intake_quota_id": self.quota.id,
                "academic_batch_ids": [self.batch.id],
                "is_nep": True,
                "is_age_factor_for_admission": True,
                "minimum_age_for_admission": 17,
                "program_bifurcation_type": "Specialization",
                "program_specializations": [
                    {"name": "AI & ML", "marksheet_display_name": "B.E. CE (AI & ML)"}
                ],
                "program_exit_levels": [
                    {"qualification_title": "UG Certificate in Computing"}
                ],
            },
            format="json",
        )
        self.assertEqual(ok_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(ok_res.data["program_specializations_data"]), 1)
        self.assertEqual(len(ok_res.data["program_exit_level_data"]), 1)
        self.assertEqual(len(ok_res.data["academic_batch_data"]), 1)
        enc_id = ok_res.data["encrypted_id"]

        detail_res = self.client.get(f"/university/api/v1/program/view/{enc_id}")
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)

        basic_res = self.client.get(
            f"/university/api/v1/program/view?fields=basic&academic_batch_id={self.batch.id}"
        )
        self.assertEqual(basic_res.status_code, status.HTTP_200_OK)
        self.assertEqual(basic_res.data["count"], 1)
        self.assertEqual(Program.objects.count(), 1)
