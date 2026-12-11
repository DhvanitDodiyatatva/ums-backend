from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APITestCase

from apps.masters.models import EligibilityHead, InputType
from apps.qualifying_heads.models import QualifyingHead

User = get_user_model()


class QualifyingHeadApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_superuser(
            email="qhadmin@ums.local",
            username="qhadmin",
            full_name="QH Admin",
            password="Password123!",
        )
        self.client.force_authenticate(user=self.user)
        call_command("seed_ums_masters")
        self.ss_type = InputType.objects.get(short_code="SS")
        self.cb_type = InputType.objects.get(short_code="CB")
        self.tf_type = InputType.objects.get(short_code="TF")

    def test_choice_input_type_requires_choices_and_persists_them(self):
        fail_res = self.client.post(
            "/university/api/v1/qualifying_head/create",
            {
                "name": "Board Name",
                "label": "Board",
                "input_type_id": self.ss_type.id,
                "preference_no": 1,
                "choices": [],
            },
            format="json",
        )
        self.assertEqual(fail_res.status_code, status.HTTP_400_BAD_REQUEST)

        ok_res = self.client.post(
            "/university/api/v1/qualifying_head/create",
            {
                "name": "Board Name",
                "label": "Board",
                "input_type_id": self.ss_type.id,
                "preference_no": 1,
                "choices": ["GSEB", "CBSE"],
            },
            format="json",
        )
        self.assertEqual(ok_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(ok_res.data["choice_data"]), 2)
        self.assertTrue(ok_res.data["encrypted_id"])

    def test_tie_breaker_and_checkbox_visibility_dependencies(self):
        target_head = QualifyingHead.objects.create(
            name="Percentage",
            label="Percentage",
            input_type=self.tf_type,
            preference_no=1,
        )

        bad_tie = self.client.post(
            "/university/api/v1/qualifying_head/create",
            {
                "name": "Has Scholarship",
                "label": "Has Scholarship?",
                "input_type_id": self.cb_type.id,
                "preference_no": 2,
                "is_tie_breaker_evaluation_head": True,
            },
            format="json",
        )
        self.assertEqual(bad_tie.status_code, status.HTTP_400_BAD_REQUEST)

        cb_res = self.client.post(
            "/university/api/v1/qualifying_head/create",
            {
                "name": "Has Scholarship",
                "label": "Has Scholarship?",
                "input_type_id": self.cb_type.id,
                "preference_no": 2,
                "is_tie_breaker_evaluation_head": True,
                "tie_breaker_evaluation_no": 1,
                "visible_head_on_true_ids": [target_head.id],
                "visible_head_on_false_ids": [],
            },
            format="json",
        )
        self.assertEqual(cb_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(cb_res.data["visible_head_on_true_data"]), 1)

    def test_qualifying_head_template_with_eligibility(self):
        head = QualifyingHead.objects.create(
            name="Seat Number",
            label="Seat No",
            input_type=self.tf_type,
            preference_no=1,
        )
        elig = EligibilityHead.objects.first()

        tpl_res = self.client.post(
            "/university/api/v1/qualifying_head_template/create",
            {
                "name": "SSC Details",
                "display_preference_no": 1,
                "qualifying_head_ids": [head.id],
                "is_eligibility_dependent": True,
                "eligibility_head_ids": [elig.id],
                "is_employer": False,
            },
            format="json",
        )
        self.assertEqual(tpl_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(tpl_res.data["qualifying_head_data"]), 1)
        self.assertEqual(len(tpl_res.data["eligibility_head_data"]), 1)

        enc_id = tpl_res.data["encrypted_id"]
        get_res = self.client.get(f"/university/api/v1/qualifying_head_template/view/{enc_id}")
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)

    def test_csv_import_and_xlsx_export(self):
        csv_content = (
            b"Name,Label,Description,Note For Students,Input Type Short Code,Preference No,Is Active\n"
            b"Roll No,Roll Number,Exam roll no,Enter roll no,TF,1,TRUE\n"
        )
        upload = SimpleUploadedFile("heads.csv", csv_content, content_type="text/csv")
        imp_res = self.client.post(
            "/university/api/v1/qualifying_head/import",
            {"file": upload},
            format="multipart",
        )
        self.assertEqual(imp_res.status_code, status.HTTP_200_OK)
        self.assertEqual(imp_res.data["created_count"], 1)

        exp_res = self.client.get("/university/api/v1/qualifying_head/export")
        self.assertEqual(exp_res.status_code, status.HTTP_200_OK)
        self.assertIn("spreadsheetml", exp_res["Content-Type"])
