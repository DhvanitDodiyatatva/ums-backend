from rest_framework import serializers

from apps.core.crypto import encrypt_id


class UmsModelSerializer(serializers.ModelSerializer):
    """Base serializer exposing a model-scoped AES-256-GCM encrypted_id for URLs."""

    encrypted_id = serializers.SerializerMethodField(read_only=True)

    def get_encrypted_id(self, obj) -> str:
        if obj.pk is None:
            return ""
        return encrypt_id(obj._meta.label_lower, obj.pk)
