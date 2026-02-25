"""
Tests for authentication views and endpoints.
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from core import UserRole

User = get_user_model()


@pytest.mark.django_db
class TestRegisterView:
    """Test user registration endpoint."""

    def test_register_success(self, api_client):
        """Test successful user registration."""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'securepass123',
            'password2': 'securepass123',
        }
        response = api_client.post('/api/v1/auth/register/', data)

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['username'] == 'newuser'
        assert response.data['email'] == 'new@example.com'
        assert User.objects.filter(username='newuser').exists()

    def test_register_password_mismatch(self, api_client):
        """Test registration with mismatched passwords."""
        data = {
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'securepass123',
            'password2': 'differentpass123',
        }
        response = api_client.post('/api/v1/auth/register/', data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not User.objects.filter(username='newuser').exists()

    def test_register_duplicate_username(self, api_client, user):
        """Test registration with duplicate username."""
        data = {
            'username': user.username,
            'email': 'different@example.com',
            'password': 'securepass123',
            'password2': 'securepass123',
        }
        response = api_client.post('/api/v1/auth/register/', data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLoginView:
    """Test user login endpoint."""

    def test_login_success(self, api_client, user):
        """Test successful login."""
        data = {
            'username': user.username,
            'password': 'testpass123',
        }
        response = api_client.post('/api/v1/auth/login/', data)

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert response.data['user']['username'] == user.username
        assert response.data['user']['email'] == user.email
        assert response.data['user']['role'] == UserRole.OPERATOR

    def test_login_invalid_credentials(self, api_client, user):
        """Test login with invalid credentials."""
        data = {
            'username': user.username,
            'password': 'wrongpassword',
        }
        response = api_client.post('/api/v1/auth/login/', data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_nonexistent_user(self, api_client):
        """Test login with nonexistent user."""
        data = {
            'username': 'nonexistent',
            'password': 'password123',
        }
        response = api_client.post('/api/v1/auth/login/', data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestUserProfileView:
    """Test user profile endpoint."""

    def test_get_profile(self, authenticated_client, user):
        """Test getting user profile."""
        response = authenticated_client.get('/api/v1/auth/profile/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['username'] == user.username
        assert response.data['email'] == user.email

    def test_update_profile(self, authenticated_client, user):
        """Test updating user profile."""
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'bio': 'Test bio',
        }
        response = authenticated_client.patch('/api/v1/auth/profile/', data)

        assert response.status_code == status.HTTP_200_OK
        user.refresh_from_db()
        assert user.first_name == 'John'
        assert user.last_name == 'Doe'

    def test_get_profile_unauthorized(self, api_client):
        """Test getting profile without authentication."""
        response = api_client.get('/api/v1/auth/profile/')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestChangePasswordView:
    """Test password change endpoint."""

    def test_change_password_success(self, authenticated_client, user):
        """Test successful password change."""
        data = {
            'old_password': 'testpass123',
            'new_password': 'newpass123',
            'new_password2': 'newpass123',
        }
        response = authenticated_client.post('/api/v1/auth/change-password/', data)

        assert response.status_code == status.HTTP_200_OK
        user.refresh_from_db()
        assert user.check_password('newpass123')

    def test_change_password_wrong_old(self, authenticated_client, user):
        """Test password change with wrong old password."""
        data = {
            'old_password': 'wrongpassword',
            'new_password': 'newpass123',
            'new_password2': 'newpass123',
        }
        response = authenticated_client.post('/api/v1/auth/change-password/', data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogoutView:
    """Test user logout endpoint."""

    def test_logout_success(self, authenticated_client, user):
        """Test successful logout."""
        refresh = RefreshToken.for_user(user)
        data = {'refresh': str(refresh)}

        response = authenticated_client.post('/api/v1/auth/logout/', data)

        assert response.status_code == status.HTTP_200_OK

