from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    """Expose safe profile details for the authenticated Super Admin."""

    role_display = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("id", "email", "username", "full_name", "role", "role_display", "is_active")
        read_only_fields = fields


class UmsTokenObtainPairSerializer(serializers.Serializer):
    """Authenticate with email or username (via identifier) and return JWT tokens + profile."""

    identifier = serializers.CharField(
        write_only=True,
        help_text="Email address or username (e.g., admin@ums.local or superadmin).",
    )
    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )

    def validate(self, attrs):
        identifier = attrs.get("identifier") or self.initial_data.get("email")
        password = attrs.get("password")

        if not identifier or not password:
            raise AuthenticationFailed("Identifier and password are required.")

        user = User.objects.filter(Q(email__iexact=identifier) | Q(username__iexact=identifier)).first()
        if user is None or not user.check_password(password):
            raise AuthenticationFailed("Invalid credentials.")
        if not user.is_active:
            raise AuthenticationFailed("User account is inactive.")

        refresh = RefreshToken.for_user(user)
        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "user": UserProfileSerializer(user).data,
        }
