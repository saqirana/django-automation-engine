"""
Models for workflow management.
"""

from django.db import models
from django.contrib.auth import get_user_model
import uuid
from core import (
    WorkflowTriggerType, WorkflowStatus, ExecutionStatus,
    ActionType, RetryStrategy
)

User = get_user_model()


class Workflow(models.Model):
    """Workflow model representing an automation workflow."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_id = models.UUIDField(help_text='Organization ID')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Trigger configuration
    trigger_type = models.CharField(
        max_length=20,
        choices=WorkflowTriggerType.choices,
        help_text='Type of workflow trigger'
    )

    # Status and versioning
    status = models.CharField(
        max_length=20,
        choices=WorkflowStatus.choices,
        default=WorkflowStatus.DRAFT
    )
    current_version = models.PositiveIntegerField(default=1)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='workflows_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='workflows_updated')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, help_text='Soft delete timestamp')

    # Activation
    is_active = models.BooleanField(default=False, help_text='Is workflow currently active')
    activated_at = models.DateTimeField(null=True, blank=True)
    deactivated_at = models.DateTimeField(null=True, blank=True)

    # Metrics
    execution_count = models.PositiveIntegerField(default=0)
    last_executed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'workflows_workflow'
        indexes = [
            models.Index(fields=['organization_id', 'is_active']),
            models.Index(fields=['organization_id', 'created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['deleted_at']),
        ]
        unique_together = [['organization_id', 'name', 'deleted_at']]
        verbose_name = 'Workflow'
        verbose_name_plural = 'Workflows'

    def __str__(self):
        return f'{self.name} ({self.trigger_type})'


class WorkflowVersion(models.Model):
    """Track workflow versions for rollback capability."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='versions')
    version_number = models.PositiveIntegerField()

    # Version content
    definition = models.JSONField(help_text='Workflow definition (steps, actions, conditions)')

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='workflow_versions_created')
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)
    change_description = models.TextField(blank=True)

    class Meta:
        db_table = 'workflows_workflow_version'
        indexes = [
            models.Index(fields=['workflow', 'version_number']),
            models.Index(fields=['is_published']),
        ]
        unique_together = [['workflow', 'version_number']]
        verbose_name = 'Workflow Version'
        verbose_name_plural = 'Workflow Versions'
        ordering = ['-version_number']

    def __str__(self):
        return f'{self.workflow.name} v{self.version_number}'


class WorkflowTrigger(models.Model):
    """Trigger configuration for a workflow."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.OneToOneField(Workflow, on_delete=models.CASCADE, related_name='trigger')

    trigger_type = models.CharField(
        max_length=20,
        choices=WorkflowTriggerType.choices
    )

    # Scheduled trigger fields
    cron_expression = models.CharField(
        max_length=100,
        blank=True,
        help_text='Cron expression for scheduled triggers'
    )
    timezone = models.CharField(max_length=50, default='UTC')

    # Event-based trigger fields
    event_name = models.CharField(
        max_length=255,
        blank=True,
        help_text='Event name for event-based triggers'
    )
    event_source = models.CharField(
        max_length=255,
        blank=True,
        help_text='Source system for events'
    )

    # Webhook trigger fields
    webhook_url = models.URLField(blank=True)
    webhook_token = models.CharField(
        max_length=255,
        blank=True,
        help_text='Token for webhook authentication'
    )

    # Additional configuration
    config = models.JSONField(default=dict, help_text='Additional trigger configuration')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'workflows_workflow_trigger'
        verbose_name = 'Workflow Trigger'
        verbose_name_plural = 'Workflow Triggers'

    def __str__(self):
        return f'Trigger for {self.workflow.name} ({self.trigger_type})'


class WorkflowAction(models.Model):
    """Action to be executed in a workflow."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='actions')

    action_type = models.CharField(
        max_length=20,
        choices=ActionType.choices
    )

    # Execution order
    order = models.PositiveIntegerField(default=0, help_text='Execution order in workflow')

    # Configuration
    config = models.JSONField(help_text='Action configuration (method, URL, payload, etc.)')

    # Retry policy
    retry_strategy = models.CharField(
        max_length=20,
        choices=RetryStrategy.choices,
        default=RetryStrategy.EXPONENTIAL_BACKOFF
    )
    max_retries = models.PositiveIntegerField(default=3)
    retry_delay = models.PositiveIntegerField(default=60, help_text='Initial delay in seconds')

    # Timeout
    timeout_seconds = models.PositiveIntegerField(default=30)

    # Idempotency
    is_idempotent = models.BooleanField(default=True)
    idempotency_key_field = models.CharField(
        max_length=255,
        blank=True,
        help_text='Field to use as idempotency key'
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'workflows_workflow_action'
        indexes = [
            models.Index(fields=['workflow', 'order']),
        ]
        verbose_name = 'Workflow Action'
        verbose_name_plural = 'Workflow Actions'
        ordering = ['order']

    def __str__(self):
        return f'{self.action_type} - {self.workflow.name}'


class ExecutionLog(models.Model):
    """Log of a workflow execution."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='executions')
    trigger = models.ForeignKey(WorkflowTrigger, on_delete=models.SET_NULL, null=True, blank=True)

    # Status
    status = models.CharField(
        max_length=20,
        choices=ExecutionStatus.choices,
        default=ExecutionStatus.PENDING
    )

    # Payload and results
    input_payload = models.JSONField(default=dict, help_text='Input data for workflow')
    output_payload = models.JSONField(default=dict, help_text='Output data from workflow')
    error_message = models.TextField(blank=True)

    # Execution details
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True, blank=True, help_text='Execution duration in milliseconds')

    # Retry tracking
    retry_count = models.PositiveIntegerField(default=0)
    is_retried = models.BooleanField(default=False)
    retried_from = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='retries'
    )

    # Trigger info
    triggered_by = models.CharField(
        max_length=50,
        choices=[
            ('scheduled', 'Scheduled'),
            ('event', 'Event'),
            ('webhook', 'Webhook'),
            ('manual', 'Manual'),
        ],
        default='manual'
    )
    triggered_by_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='triggered_executions'
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    correlation_id = models.CharField(max_length=255, blank=True, help_text='Trace correlation ID')

    class Meta:
        db_table = 'workflows_execution_log'
        indexes = [
            models.Index(fields=['workflow', 'created_at']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['completed_at']),
            models.Index(fields=['correlation_id']),
        ]
        verbose_name = 'Execution Log'
        verbose_name_plural = 'Execution Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.workflow.name} - {self.status} - {self.created_at}'


class ActionExecutionLog(models.Model):
    """Log of an individual action execution within a workflow."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    execution_log = models.ForeignKey(ExecutionLog, on_delete=models.CASCADE, related_name='action_logs')
    action = models.ForeignKey(WorkflowAction, on_delete=models.CASCADE, related_name='execution_logs')

    # Status
    status = models.CharField(
        max_length=20,
        choices=ExecutionStatus.choices,
        default=ExecutionStatus.PENDING
    )

    # Payload and results
    input_data = models.JSONField(default=dict)
    output_data = models.JSONField(default=dict)
    error_message = models.TextField(blank=True)

    # Execution details
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    duration_ms = models.PositiveIntegerField(null=True, blank=True)

    # Retry tracking
    retry_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'workflows_action_execution_log'
        indexes = [
            models.Index(fields=['execution_log']),
            models.Index(fields=['action']),
            models.Index(fields=['status']),
        ]
        verbose_name = 'Action Execution Log'
        verbose_name_plural = 'Action Execution Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.action.action_type} - {self.status}'

