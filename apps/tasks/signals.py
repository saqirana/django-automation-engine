"""
Signals for connecting models to tasks.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from apps.workflows.models import Workflow


@receiver(post_save, sender=Workflow)
def on_workflow_saved(sender, instance, created, **kwargs):
    """
    Signal handler for when a workflow is saved.
    Could be used to trigger indexing, cache invalidation, etc.
    """
    pass

