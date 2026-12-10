from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from apps.academic_years.models import AcademicYear

User = get_user_model()


class AcademicYearApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="ayadmin@ums.local",
            username="ayadmin",
            full_name="AY Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)

    def test_academic_year_crud_and_soft_delete(self):
        create_res = self.client.post(
            "/university/api/v1/academicyear/create",
            {"name": "2025-26", "start_date": "2025-06-01", "end_date": "2026-05-31"},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        ay_enc_id = create_res.data["encrypted_id"]
        self.assertTrue(ay_enc_id)

        list_res = self.client.get("/university/api/v1/academicyear/view?limit=10")
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 1)
        self.assertEqual(list_res.data["results"][0]["name"], "2025-26")

        detail_res = self.client.get(f"/university/api/v1/academicyear/view/{ay_enc_id}")
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data["results"]["name"], "2025-26")

        update_res = self.client.patch(
            f"/university/api/v1/academicyear/update/{ay_enc_id}",
            {"name": "2025-2026"},
            format="json",
        )
        self.assertEqual(update_res.status_code, status.HTTP_200_OK)
        self.assertEqual(update_res.data["name"], "2025-2026")

        del_res = self.client.delete(f"/university/api/v1/academicyear/delete/{ay_enc_id}")
        self.assertEqual(del_res.status_code, status.HTTP_200_OK)
        self.assertEqual(AcademicYear.objects.count(), 0)
        self.assertEqual(AcademicYear.all_objects.count(), 1)

    def test_rejects_end_date_before_start_date(self):
        res = self.client.post(
            "/university/api/v1/academicyear/create",
            {"name": "Invalid AY", "start_date": "2026-06-01", "end_date": "2026-05-01"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_rejects_duplicate_name_case_insensitive(self):
        AcademicYear.objects.create(name="2024-25", start_date="2024-06-01", end_date="2025-05-31")
        res = self.client.post(
            "/university/api/v1/academicyear/create",
            {"name": " 2024-25 ", "start_date": "2024-06-01", "end_date": "2025-05-31"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
