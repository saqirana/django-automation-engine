"""
Rules app for managing workflow rules and conditions.
"""

from django.apps import AppConfig


class RulesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.rules'
    verbose_name = 'Rules'

