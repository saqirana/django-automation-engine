"""
Admin configuration for rules models.
"""

from django.contrib import admin
from apps.rules.models import Rule, RuleCondition, RuleEvaluationLog


@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    """Admin interface for Rule model."""
    list_display = ('name', 'workflow', 'is_active', 'version', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description', 'workflow__name')
    readonly_fields = ('id', 'created_at', 'updated_at')
    ordering = ('-created_at',)


@admin.register(RuleCondition)
class RuleConditionAdmin(admin.ModelAdmin):
    """Admin interface for RuleCondition model."""
    list_display = ('rule', 'field_name', 'operator', 'logical_operator', 'order')
    list_filter = ('operator', 'logical_operator')
    search_fields = ('field_name', 'rule__name')
    readonly_fields = ('id', 'created_at')
    ordering = ('rule', 'order')


@admin.register(RuleEvaluationLog)
class RuleEvaluationLogAdmin(admin.ModelAdmin):
    """Admin interface for RuleEvaluationLog model."""
    list_display = ('rule', 'result', 'evaluated_at', 'evaluation_time_ms')
    list_filter = ('result', 'evaluated_at')
    search_fields = ('rule__name',)
    readonly_fields = ('id', 'evaluated_at')
    ordering = ('-evaluated_at',)

