"""
Models for authentication and user management.
"""

from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid
from core import UserRole


class CustomUser(AbstractUser):
    """Extended user model with additional fields."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.OPERATOR,
        help_text='User role for RBAC'
    )
    organization_id = models.UUIDField(null=True, blank=True, help_text='Organization this user belongs to')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, help_text='Soft delete timestamp')

    # Profile information
    phone = models.CharField(max_length=20, blank=True)
    avatar_url = models.URLField(blank=True)
    bio = models.TextField(blank=True)

    # Preferences
    timezone = models.CharField(max_length=50, default='UTC')
    notification_preferences = models.JSONField(
        default=dict,
        help_text='User notification preferences'
    )

    class Meta:
        db_table = 'auth_custom_user'
        indexes = [
            models.Index(fields=['organization_id', 'is_active']),
            models.Index(fields=['email']),
            models.Index(fields=['created_at']),
            models.Index(fields=['deleted_at']),
        ]
        verbose_name = 'Custom User'
        verbose_name_plural = 'Custom Users'

    def __str__(self):
        return f'{self.get_full_name()} ({self.email})'

    def get_full_name(self):
        """Return the user's full name."""
        return f'{self.first_name} {self.last_name}'.strip() or self.username


class TokenBlacklist(models.Model):
    """Store blacklisted JWT tokens for logout functionality."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='blacklisted_tokens')
    token = models.TextField(help_text='Blacklisted token')
    blacklisted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(help_text='Token expiration time')

    class Meta:
        db_table = 'auth_token_blacklist'
        indexes = [
            models.Index(fields=['user', 'expires_at']),
            models.Index(fields=['expires_at']),
        ]
        verbose_name = 'Token Blacklist'
        verbose_name_plural = 'Token Blacklists'

    def __str__(self):
        return f'Blacklisted token for {self.user.email}'

