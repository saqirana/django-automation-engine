"""
Models for audit trail and change tracking.
"""

from django.db import models
from django.contrib.auth import get_user_model
import uuid
from core import AuditAction

User = get_user_model()


class AuditLog(models.Model):
    """Immutable audit log for all important actions."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Action details
    action = models.CharField(
        max_length=20,
        choices=AuditAction.choices,
        help_text='Type of action performed'
    )

    # Resource details
    resource_type = models.CharField(max_length=100, help_text='Type of resource (workflow, rule, etc.)')
    resource_id = models.UUIDField(help_text='ID of the resource')
    resource_name = models.CharField(max_length=255, blank=True, help_text='Name or identifier of resource')

    # User and organization
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    organization_id = models.UUIDField(help_text='Organization the action belongs to')

    # Changes
    old_values = models.JSONField(default=dict, blank=True, help_text='Previous values before change')
    new_values = models.JSONField(default=dict, blank=True, help_text='New values after change')

    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'audit_audit_log'
        indexes = [
            models.Index(fields=['organization_id', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['action']),
        ]
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.action} - {self.resource_type}:{self.resource_id}'

