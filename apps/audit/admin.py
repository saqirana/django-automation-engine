"""
Admin configuration for audit models.
"""

from django.contrib import admin
from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin interface for AuditLog model."""
    list_display = ('action', 'resource_type', 'user', 'timestamp')
    list_filter = ('action', 'resource_type', 'timestamp')
    search_fields = ('resource_name', 'user__email', 'user__username', 'resource_id')
    readonly_fields = ('id', 'timestamp', 'action', 'resource_type', 'resource_id', 'old_values', 'new_values')
    ordering = ('-timestamp',)

    def has_add_permission(self, request):
        """Prevent manual creation of audit logs."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of audit logs."""
        return False

    def has_change_permission(self, request, obj=None):
        """Prevent changes to audit logs."""
        return False

