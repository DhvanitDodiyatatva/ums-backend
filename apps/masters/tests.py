from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from apps.masters.models import Faculty, InputType

User = get_user_model()


class MastersApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="testadmin@ums.local",
            username="testadmin",
            full_name="Test Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)

    def test_seed_command_populates_input_types(self):
        call_command("seed_ums_masters")
        self.assertEqual(InputType.objects.count(), 13)

    def test_faculty_and_bos_crud_cycle_with_encrypted_ids(self):
        res = self.client.post(
            "/university/api/v1/faculty/create",
            {"name": "Faculty of Commerce", "code": "FOC", "short_name": "FOC"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        faculty_id = res.data["id"]
        faculty_enc_id = res.data["encrypted_id"]
        self.assertTrue(faculty_enc_id)

        # Raw numeric ID in detail URL must be rejected
        raw_res = self.client.get(f"/university/api/v1/faculty/view/{faculty_id}")
        self.assertEqual(raw_res.status_code, status.HTTP_404_NOT_FOUND)

        # Encrypted ID in detail URL succeeds
        enc_res = self.client.get(f"/university/api/v1/faculty/view/{faculty_enc_id}")
        self.assertEqual(enc_res.status_code, status.HTTP_200_OK)

        bos_res = self.client.post(
            "/university/api/v1/bos/create",
            {"name": "BOS Accounting", "faculty_id": faculty_id, "bos_chair": "Dr. Shah"},
            format="json",
        )
        self.assertEqual(bos_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(bos_res.data["faculty_name"], "Faculty of Commerce")

        # Cross-model encrypted ID must be rejected
        cross_res = self.client.get(f"/university/api/v1/bos/view/{faculty_enc_id}")
        self.assertEqual(cross_res.status_code, status.HTTP_404_NOT_FOUND)

        list_res = self.client.get("/university/api/v1/bos/view?is_approved=all&limit=10")
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 1)

        del_res = self.client.delete(f"/university/api/v1/bos/delete/{bos_res.data['encrypted_id']}")
        self.assertEqual(del_res.status_code, status.HTTP_200_OK)
        self.assertTrue(Faculty.objects.filter(pk=faculty_id).exists())

    def test_academic_batch_date_validation(self):
        res = self.client.post(
            "/university/api/v1/academic_batch/create",
            {"name": "Invalid Batch", "start_date": "2026-06-01", "end_date": "2026-05-01"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_ordering_filter_on_masters(self):
        call_command("seed_ums_masters")
        asc_res = self.client.get("/university/api/v1/academic_batch/view?is_approved=all&ordering=name&limit=10")
        desc_res = self.client.get("/university/api/v1/academic_batch/view?is_approved=all&ordering=-name&limit=10")
        self.assertEqual(asc_res.status_code, status.HTTP_200_OK)
        asc_names = [r["name"] for r in asc_res.data["results"]]
        desc_names = [r["name"] for r in desc_res.data["results"]]
        self.assertEqual(asc_names, sorted(asc_names))
        self.assertEqual(desc_names, sorted(desc_names, reverse=True))
