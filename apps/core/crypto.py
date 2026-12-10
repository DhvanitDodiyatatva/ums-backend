import base64
import hashlib
import hmac
from functools import lru_cache

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings


@lru_cache(maxsize=4)
def _derive_keys(secret: str) -> tuple[bytes, bytes]:
    aes_key = hashlib.sha256(f"ums-id-aes:{secret}".encode("utf-8")).digest()
    nonce_key = hashlib.sha256(f"ums-id-nonce:{secret}".encode("utf-8")).digest()
    return aes_key, nonce_key


def _get_secret() -> str:
    return getattr(settings, "ID_ENCRYPTION_KEY", "") or settings.SECRET_KEY


def encrypt_id(model_label: str, pk: int) -> str:
    """Encrypt an integer primary key into a model-scoped URL-safe AES-256-GCM token."""
    aes_key, nonce_key = _derive_keys(_get_secret())
    aad = model_label.encode("utf-8")
    plaintext = str(pk).encode("utf-8")
    nonce = hmac.new(nonce_key, f"{model_label}:{pk}".encode("utf-8"), hashlib.sha256).digest()[:12]
    ciphertext = AESGCM(aes_key).encrypt(nonce, plaintext, aad)
    return base64.urlsafe_b64encode(nonce + ciphertext).decode("ascii").rstrip("=")


def decrypt_id(model_label: str, token: str) -> int | None:
    """Decrypt and verify a model-scoped URL-safe token back to an integer primary key."""
    if not token or not isinstance(token, str):
        return None
    try:
        padded = token + "=" * (-len(token) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        if len(raw) <= 28:  # 12-byte nonce + at least 1-byte payload + 16-byte GCM tag
            return None
        nonce, ciphertext = raw[:12], raw[12:]
        aes_key, _ = _derive_keys(_get_secret())
        plaintext = AESGCM(aes_key).decrypt(nonce, ciphertext, model_label.encode("utf-8"))
        pk = int(plaintext.decode("utf-8"))
        return pk if pk > 0 else None
    except (ValueError, UnicodeDecodeError, InvalidTag):
        return None
