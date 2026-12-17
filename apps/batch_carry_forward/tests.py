from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from apps.courses.models import Course, CourseOffering
from apps.masters.models import AcademicBatch, BoardOfStudies, Department, Faculty
from apps.programs.models import Program, ProgramAcademicBatch

User = get_user_model()


class BatchCarryForwardApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="bcfadmin@ums.local",
            username="bcfadmin",
            full_name="BCF Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)
        call_command("seed_ums_masters")

        batches = list(AcademicBatch.objects.order_by("start_date"))
        self.from_batch = batches[0]
        self.to_batch = batches[1]

        faculty = Faculty.objects.first()
        dept = Department.objects.first()
        bos = BoardOfStudies.objects.filter(faculty=faculty).first()

        self.program = Program.objects.create(
            faculty=faculty,
            department=dept,
            name="B.E. Computer Engineering",
            code="BE-CE",
            short_name="B.E.(CE)",
        )
        ProgramAcademicBatch.objects.create(program=self.program, academic_batch=self.from_batch)

        self.course = Course.objects.create(
            name="Algorithms",
            code="CS-301",
            faculty=faculty,
            bos=bos,
        )
        CourseOffering.objects.create(
            academic_batch=self.from_batch,
            course=self.course,
            program=self.program,
            term_number=3,
            term_name="Semester 3",
            is_core=True,
        )

    def test_rejects_same_source_and_target_batch(self):
        res = self.client.post(
            "/university/api/v1/academic_batch_carry_forward/submit",
            {
                "from_academic_batch_id": self.from_batch.id,
                "to_academic_batch_id": self.from_batch.id,
                "is_mapped_course_carried_forward": True,
                "program_ids": [self.program.id],
            },
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_carry_forward_programs_and_offerings_is_idempotent(self):
        res1 = self.client.post(
            "/university/api/v1/academic_batch_carry_forward/submit",
            {
                "from_academic_batch_id": self.from_batch.id,
                "to_academic_batch_id": self.to_batch.id,
                "is_mapped_course_carried_forward": True,
                "program_ids": [self.program.id],
            },
            format="json",
        )
        self.assertEqual(res1.status_code, status.HTTP_200_OK)
        self.assertEqual(res1.data["programs_carried_count"], 1)
        self.assertEqual(res1.data["offerings_carried_count"], 1)
        self.assertTrue(
            ProgramAcademicBatch.objects.filter(
                program=self.program, academic_batch=self.to_batch
            ).exists()
        )
        self.assertTrue(
            CourseOffering.objects.filter(
                academic_batch=self.to_batch, program=self.program, course=self.course
            ).exists()
        )

        # Second run should skip duplicates cleanly
        res2 = self.client.post(
            "/university/api/v1/academic_batch_carry_forward/submit",
            {
                "from_academic_batch_id": self.from_batch.id,
                "to_academic_batch_id": self.to_batch.id,
                "is_mapped_course_carried_forward": True,
                "program_ids": [self.program.id],
            },
            format="json",
        )
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertEqual(res2.data["programs_carried_count"], 0)
        self.assertEqual(res2.data["programs_skipped_count"], 1)
        self.assertEqual(res2.data["offerings_carried_count"], 0)
        self.assertEqual(res2.data["offerings_skipped_count"], 1)

        hist_res = self.client.get("/university/api/v1/academic_batch_carry_forward/history?limit=10")
        self.assertEqual(hist_res.status_code, status.HTTP_200_OK)
        self.assertEqual(hist_res.data["count"], 2)
