from django.test import SimpleTestCase

from apps.core.crypto import decrypt_id, encrypt_id


class EncryptedIdCryptoTests(SimpleTestCase):
    def test_encrypt_decrypt_roundtrip_and_model_scoping(self):
        token = encrypt_id("masters.faculty", 42)
        self.assertNotEqual(token, "42")
        self.assertEqual(decrypt_id("masters.faculty", token), 42)
        # Token for one model must not decrypt under another model label
        self.assertIsNone(decrypt_id("masters.department", token))
        # Raw numeric ID or tampered token must fail
        self.assertIsNone(decrypt_id("masters.faculty", "42"))
        self.assertIsNone(decrypt_id("masters.faculty", token[:-1] + ("A" if token[-1] != "A" else "B")))
