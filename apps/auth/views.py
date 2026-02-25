"""
Views for authentication endpoints.
"""

from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.auth.serializers import (
    UserSerializer, UserCreateSerializer, CustomTokenObtainPairSerializer,
    LoginSerializer, ChangePasswordSerializer, UserUpdateSerializer
)
from apps.auth.models import CustomUser
from apps.auth.permissions import IsAdmin
from django.utils.timezone import now
import logging

logger = logging.getLogger(__name__)


class RegisterView(generics.CreateAPIView):
    """
    User registration endpoint.
    POST /api/v1/auth/register/
    """
    queryset = CustomUser.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        """Register a new user."""
        response = super().create(request, *args, **kwargs)

        if response.status_code == status.HTTP_201_CREATED:
            logger.info(f'New user registered: {response.data.get("username")}')

        return response


class LoginView(TokenObtainPairView):
    """
    User login endpoint that returns JWT tokens.
    POST /api/v1/auth/login/
    """
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """Handle login."""
        response = super().post(request, *args, **kwargs)

        if response.status_code == status.HTTP_200_OK:
            logger.info(f'User login: {request.data.get("username")}')

        return response


class TokenRefreshView(TokenRefreshView):
    """
    Refresh JWT access token.
    POST /api/v1/auth/refresh/
    """
    permission_classes = [AllowAny]


class LogoutView(generics.GenericAPIView):
    """
    User logout endpoint that blacklists the refresh token.
    POST /api/v1/auth/logout/
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Logout user by blacklisting token."""
        try:
            from rest_framework_simplejwt.tokens import RefreshToken
            from apps.auth.models import TokenBlacklist

            refresh_token = request.data.get('refresh')

            if refresh_token:
                token = RefreshToken(refresh_token)
                # Add to blacklist
                TokenBlacklist.objects.create(
                    user=request.user,
                    token=str(refresh_token),
                    expires_at=token.get_exp_datetime()
                )
                logger.info(f'User logout: {request.user.email}')

                return Response(
                    {'detail': 'Logout successful.'},
                    status=status.HTTP_200_OK
                )

            return Response(
                {'detail': 'Refresh token is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            logger.error(f'Logout error: {str(e)}', exc_info=True)
            return Response(
                {'detail': 'Logout failed.'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get or update current user profile.
    GET /api/v1/auth/profile/
    PATCH /api/v1/auth/profile/
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        """Get current authenticated user."""
        return self.request.user

    def get_serializer_class(self):
        """Use different serializer for update."""
        if self.request.method in ['PATCH', 'PUT']:
            return UserUpdateSerializer
        return UserSerializer


class ChangePasswordView(generics.GenericAPIView):
    """
    Change user password.
    POST /api/v1/auth/change-password/
    """
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Change user password."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        logger.info(f'Password changed for user: {request.user.email}')

        return Response(
            {'detail': 'Password changed successfully.'},
            status=status.HTTP_200_OK
        )


class UserListView(generics.ListAPIView):
    """
    List all users (admin only).
    GET /api/v1/auth/users/
    """
    queryset = CustomUser.objects.filter(deleted_at__isnull=True)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    filterset_fields = ['role', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'username', 'email']
    ordering = ['-created_at']


class UserDetailView(generics.RetrieveUpdateAPIView):
    """
    Get or update user details (admin only).
    GET /api/v1/auth/users/{id}/
    PATCH /api/v1/auth/users/{id}/
    """
    queryset = CustomUser.objects.filter(deleted_at__isnull=True)
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    lookup_field = 'id'

