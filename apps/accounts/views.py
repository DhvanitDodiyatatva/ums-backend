from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.serializers import UmsTokenObtainPairSerializer, UserProfileSerializer


class LoginView(APIView):
    """Obtain access & refresh JWT tokens for Super Admin."""

    permission_classes = [AllowAny]
    authentication_classes = []
    serializer_class = UmsTokenObtainPairSerializer

    @extend_schema(request=UmsTokenObtainPairSerializer)
    def post(self, request):
        serializer = UmsTokenObtainPairSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class RefreshView(TokenRefreshView):
    """Refresh an expired access JWT token."""

    permission_classes = [AllowAny]
    authentication_classes = []


class LogoutView(APIView):
    """Blacklist refresh token on sign out."""

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        return Response({"message": "Logged out successfully."}, status=status.HTTP_200_OK)


class MeView(APIView):
    """Return currently authenticated Super Admin profile."""

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data, status=status.HTTP_200_OK)
