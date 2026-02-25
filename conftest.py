"""
Conftest for pytest fixtures and configuration.
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from core import UserRole
import uuid

User = get_user_model()


@pytest.fixture
def api_client():
    """Create an API client for testing."""
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, user):
    """Create an authenticated API client."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def user():
    """Create a test user."""
    return User.objects.create_user(
        username='testuser',
        email='test@example.com',
        password='testpass123',
        role=UserRole.OPERATOR,
        organization_id=uuid.uuid4(),
    )


@pytest.fixture
def admin_user():
    """Create a test admin user."""
    return User.objects.create_user(
        username='admin',
        email='admin@example.com',
        password='adminpass123',
        role=UserRole.ADMIN,
        organization_id=uuid.uuid4(),
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def workflow_manager_user():
    """Create a test workflow manager user."""
    return User.objects.create_user(
        username='manager',
        email='manager@example.com',
        password='managerpass123',
        role=UserRole.WORKFLOW_MANAGER,
        organization_id=uuid.uuid4(),
    )


@pytest.fixture
def organization_id():
    """Create a test organization ID."""
    return uuid.uuid4()

