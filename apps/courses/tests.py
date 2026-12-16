from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from apps.courses.models import Course, CourseGroup, CourseOffering
from apps.masters.models import AcademicBatch, BoardOfStudies, Faculty

User = get_user_model()


class CoursesApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="courseadmin@ums.local",
            username="courseadmin",
            full_name="Course Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)
        call_command("seed_ums_masters")
        self.faculty = Faculty.objects.first()
        self.bos = BoardOfStudies.objects.filter(faculty=self.faculty).first()
        self.batch = AcademicBatch.objects.first()

    def test_course_group_and_policy_validation(self):
        grp_res = self.client.post(
            "/university/api/v1/course_group/create",
            {"name": "Department Electives", "is_approved": True},
            format="json",
        )
        self.assertEqual(grp_res.status_code, status.HTTP_201_CREATED)
        grp_id = grp_res.data["id"]

        bad_pol = self.client.post(
            "/university/api/v1/course_group_policy/create",
            {
                "name": "Invalid Policy",
                "course_group_id": grp_id,
                "min_courses": 3,
                "max_courses": 1,
            },
            format="json",
        )
        self.assertEqual(bad_pol.status_code, status.HTTP_400_BAD_REQUEST)

        ok_pol = self.client.post(
            "/university/api/v1/course_group_policy/create",
            {
                "name": "Elective Basket 1",
                "course_group_id": grp_id,
                "min_courses": 1,
                "max_courses": 2,
                "is_approved": True,
            },
            format="json",
        )
        self.assertEqual(ok_pol.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ok_pol.data["course_group_name"], "Department Electives")

    def test_course_7_tabs_and_offerings_with_encrypted_ids(self):
        c_res = self.client.post(
            "/university/api/v1/course/create",
            {
                "name": "Data Structures",
                "code": "CS-201",
                "short_name": "DS",
                "faculty_id": self.faculty.id,
                "bos_id": self.bos.id,
                "is_approved": True,
            },
            format="json",
        )
        self.assertEqual(c_res.status_code, status.HTTP_201_CREATED)
        course_id = c_res.data["id"]
        course_enc_id = c_res.data["encrypted_id"]

        # Tab 1: Evaluation Matrix
        m_res = self.client.post(
            "/university/api/v1/course_eval_matrix/create",
            {
                "course_encrypted_id": course_enc_id,
                "name": "Theory + Practical",
                "theory_hrs_per_week": 3,
                "practical_hrs_per_week": 2,
                "tutorial_hrs_per_week": 0,
                "credits": 4,
                "internal_total_theory_marks": 30,
                "internal_passing_theory_marks": 12,
                "external_total_theory_marks": 70,
                "external_passing_theory_marks": 28,
                "final_total_marks": 100,
                "final_passing_marks": 40,
                "is_approved": True,
            },
            format="json",
        )
        self.assertEqual(m_res.status_code, status.HTTP_201_CREATED)

        # Tab 2: Syllabus Detail
        syl_res = self.client.post(
            "/university/api/v1/course_syllabus_detail/save",
            {
                "course_id": course_enc_id,
                "items": [{"content": "<p>Arrays & Linked Lists</p>", "content_hours": 10}],
            },
            format="json",
        )
        self.assertEqual(syl_res.status_code, status.HTTP_200_OK)
        syl_id = syl_res.data["results"][0]["id"]

        # Tab 3: Practical Tutorial
        prac_res = self.client.post(
            "/university/api/v1/course_practical_tutorial_detail/save",
            {
                "course_id": course_enc_id,
                "items": [{"content": "<p>Implement Stack</p>", "content_hours": 2}],
            },
            format="json",
        )
        self.assertEqual(prac_res.status_code, status.HTTP_200_OK)
        prac_id = prac_res.data["results"][0]["id"]

        # Tab 4 & 5: Books & Materials
        book_res = self.client.post(
            "/university/api/v1/course_reference_book/save",
            {"course_id": course_enc_id, "items": [{"book_name": "CLRS", "reference_link": "https://mitpress.mit.edu"}]},
            format="json",
        )
        self.assertEqual(book_res.status_code, status.HTTP_200_OK)

        mat_res = self.client.post(
            "/university/api/v1/course_supplementary_learning_material/save",
            {"course_id": course_enc_id, "items": [{"name": "VisuAlgo", "material_link": "https://visualgo.net"}]},
            format="json",
        )
        self.assertEqual(mat_res.status_code, status.HTTP_200_OK)

        # Tab 6: Course Outcome
        co_res = self.client.post(
            "/university/api/v1/course_outcome/save",
            {
                "course_id": course_enc_id,
                "items": [
                    {
                        "statement": "<p>Analyze linear data structures</p>",
                        "weightage": 25,
                        "syllabus_detail_ids": [syl_id],
                        "practical_tutorial_ids": [prac_id],
                    }
                ],
            },
            format="json",
        )
        self.assertEqual(co_res.status_code, status.HTTP_200_OK)
        self.assertEqual(co_res.data["results"][0]["syllabus_detail_ids"], [syl_id])

        # Course Offerings modal query
        course_obj = Course.objects.get(pk=course_id)
        grp = CourseGroup.objects.create(name="Core Group")
        CourseOffering.objects.create(
            academic_batch=self.batch,
            course=course_obj,
            program_name="B.E. Computer Engineering",
            program_code="BE-CE",
            program_level_name="Under Graduate",
            term_number=3,
            term_name="Semester 3",
            is_core=True,
        )
        self.assertTrue(grp.pk)
        off_res = self.client.get(f"/university/api/v1/course_offerings/{course_enc_id}?search=Computer&limit=10")
        self.assertEqual(off_res.status_code, status.HTTP_200_OK)
        self.assertEqual(off_res.data["results"]["count"], 1)
