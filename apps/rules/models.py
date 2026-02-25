"""
Models for workflow rules and conditions.
"""

from django.db import models
from django.contrib.auth import get_user_model
from apps.workflows.models import Workflow
import uuid

User = get_user_model()


class Rule(models.Model):
    """Rule model for defining conditions in workflows."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(Workflow, on_delete=models.CASCADE, related_name='rules')

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Rule definition - JSON structure representing conditions
    rule_definition = models.JSONField(help_text='Rule conditions in JSON format')

    # Versioning and status
    version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='rules_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='rules_updated')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, help_text='Soft delete timestamp')

    class Meta:
        db_table = 'rules_rule'
        indexes = [
            models.Index(fields=['workflow', 'is_active']),
            models.Index(fields=['created_at']),
            models.Index(fields=['deleted_at']),
        ]
        verbose_name = 'Rule'
        verbose_name_plural = 'Rules'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.workflow.name})'


class RuleCondition(models.Model):
    """Individual condition in a rule."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='conditions')

    # Condition definition
    field_name = models.CharField(max_length=255, help_text='Field to evaluate')
    operator = models.CharField(
        max_length=20,
        help_text='Comparison operator (eq, ne, gt, lt, in, contains, etc.)'
    )
    value = models.JSONField(help_text='Value to compare against')

    # Logical grouping
    logical_operator = models.CharField(
        max_length=10,
        choices=[('AND', 'AND'), ('OR', 'OR')],
        default='AND',
        help_text='Logical operator for combining with other conditions'
    )

    # Nesting for complex conditions
    parent_condition = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='nested_conditions'
    )

    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'rules_rule_condition'
        indexes = [
            models.Index(fields=['rule']),
            models.Index(fields=['parent_condition']),
        ]
        verbose_name = 'Rule Condition'
        verbose_name_plural = 'Rule Conditions'
        ordering = ['order']

    def __str__(self):
        return f'{self.field_name} {self.operator} {self.value}'


class RuleEvaluationLog(models.Model):
    """Log of rule evaluations for debugging and auditing."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    rule = models.ForeignKey(Rule, on_delete=models.CASCADE, related_name='evaluation_logs')

    # Evaluation result
    input_data = models.JSONField(help_text='Input data used for evaluation')
    result = models.BooleanField(help_text='Evaluation result (True/False)')
    evaluation_details = models.JSONField(default=dict, help_text='Detailed evaluation results per condition')

    # Error tracking
    error_message = models.TextField(blank=True)

    # Metadata
    evaluated_at = models.DateTimeField(auto_now_add=True)
    evaluation_time_ms = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'rules_rule_evaluation_log'
        indexes = [
            models.Index(fields=['rule', 'evaluated_at']),
            models.Index(fields=['result']),
        ]
        verbose_name = 'Rule Evaluation Log'
        verbose_name_plural = 'Rule Evaluation Logs'
        ordering = ['-evaluated_at']

    def __str__(self):
        return f'{self.rule.name} - {self.result}'

