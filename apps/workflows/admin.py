"""
Admin configuration for workflow models.
"""

from django.contrib import admin
from apps.workflows.models import (
    Workflow, WorkflowVersion, WorkflowTrigger,
    WorkflowAction, ExecutionLog, ActionExecutionLog
)


@admin.register(Workflow)
class WorkflowAdmin(admin.ModelAdmin):
    """Admin interface for Workflow model."""
    list_display = ('name', 'trigger_type', 'status', 'is_active', 'created_at')
    list_filter = ('status', 'is_active', 'trigger_type', 'created_at')
    search_fields = ('name', 'description', 'organization_id')
    readonly_fields = ('id', 'created_at', 'updated_at', 'execution_count')
    ordering = ('-created_at',)

    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'description', 'organization_id')
        }),
        ('Trigger', {
            'fields': ('trigger_type', 'status', 'is_active')
        }),
        ('Versioning', {
            'fields': ('current_version',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'updated_by', 'created_at', 'updated_at', 'deleted_at')
        }),
        ('Metrics', {
            'fields': ('execution_count', 'last_executed_at', 'activated_at', 'deactivated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(WorkflowVersion)
class WorkflowVersionAdmin(admin.ModelAdmin):
    """Admin interface for WorkflowVersion model."""
    list_display = ('workflow', 'version_number', 'is_published', 'created_at')
    list_filter = ('is_published', 'created_at')
    search_fields = ('workflow__name',)
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)


@admin.register(WorkflowTrigger)
class WorkflowTriggerAdmin(admin.ModelAdmin):
    """Admin interface for WorkflowTrigger model."""
    list_display = ('workflow', 'trigger_type', 'created_at')
    list_filter = ('trigger_type', 'created_at')
    search_fields = ('workflow__name', 'cron_expression', 'event_name')
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(WorkflowAction)
class WorkflowActionAdmin(admin.ModelAdmin):
    """Admin interface for WorkflowAction model."""
    list_display = ('workflow', 'action_type', 'order', 'is_idempotent')
    list_filter = ('action_type', 'is_idempotent')
    search_fields = ('workflow__name',)
    readonly_fields = ('id', 'created_at', 'updated_at')
    ordering = ('workflow', 'order')


@admin.register(ExecutionLog)
class ExecutionLogAdmin(admin.ModelAdmin):
    """Admin interface for ExecutionLog model."""
    list_display = ('workflow', 'status', 'triggered_by', 'created_at', 'duration_ms')
    list_filter = ('status', 'triggered_by', 'created_at')
    search_fields = ('workflow__name', 'correlation_id')
    readonly_fields = ('id', 'created_at', 'duration_ms')
    ordering = ('-created_at',)


@admin.register(ActionExecutionLog)
class ActionExecutionLogAdmin(admin.ModelAdmin):
    """Admin interface for ActionExecutionLog model."""
    list_display = ('action', 'status', 'created_at', 'duration_ms')
    list_filter = ('status', 'created_at')
    search_fields = ('execution_log__workflow__name',)
    readonly_fields = ('id', 'created_at')
    ordering = ('-created_at',)

