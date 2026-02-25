"""
Celery tasks for asynchronous workflow execution.
"""

import logging
from celery import shared_task
from django.utils.timezone import now
from django.db.models import F
from datetime import timedelta
from apps.workflows.models import Workflow, ExecutionLog
import json

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def execute_workflow(self, workflow_id, trigger_data=None):
    """
    Execute a workflow asynchronously.

    Args:
        workflow_id: UUID of the workflow to execute
        trigger_data: Data that triggered the workflow

    Returns:
        UUID of the execution log
    """
    try:
        workflow = Workflow.objects.get(id=workflow_id)

        # Create execution log
        execution = ExecutionLog.objects.create(
            workflow=workflow,
            input_payload=trigger_data or {},
            status='running',
            started_at=now(),
            triggered_by='event',
        )

        logger.info(f'Starting workflow execution: {workflow.name} (ID: {execution.id})')

        try:
            # Execute workflow actions (simplified version - will be expanded)
            # This is a placeholder for the actual workflow execution logic

            execution.status = 'success'
            execution.completed_at = now()
            execution.output_payload = {'message': 'Workflow executed successfully'}

        except Exception as e:
            logger.error(f'Workflow execution failed: {str(e)}', exc_info=True)
            execution.status = 'failed'
            execution.error_message = str(e)
            execution.completed_at = now()

            # Retry logic
            if execution.retry_count < 3:
                execution.status = 'retrying'
                execution.retry_count += 1
                raise self.retry(exc=e, countdown=60 * execution.retry_count)

        finally:
            # Calculate duration
            if execution.started_at and execution.completed_at:
                duration = (execution.completed_at - execution.started_at).total_seconds() * 1000
                execution.duration_ms = int(duration)

            execution.save()

            # Update workflow metrics
            workflow.execution_count = F('execution_count') + 1
            workflow.last_executed_at = now()
            workflow.save(update_fields=['execution_count', 'last_executed_at'])

        return str(execution.id)

    except Workflow.DoesNotExist:
        logger.error(f'Workflow not found: {workflow_id}')
        raise
    except Exception as e:
        logger.error(f'Unexpected error in execute_workflow: {str(e)}', exc_info=True)
        raise


@shared_task
def evaluate_scheduled_triggers():
    """
    Evaluate all scheduled triggers and execute matching workflows.
    This task runs every minute (configured in Celery Beat).
    """
    try:
        from croniter import croniter
        from apps.workflows.models import WorkflowTrigger

        triggers = WorkflowTrigger.objects.filter(
            trigger_type='scheduled',
            workflow__is_active=True
        ).select_related('workflow')

        current_time = now()
        executed_count = 0

        for trigger in triggers:
            try:
                cron = croniter(trigger.cron_expression, current_time)
                last_execution = trigger.workflow.last_executed_at

                # Check if workflow should be executed now
                if last_execution is None or cron.get_prev() > last_execution:
                    execute_workflow.delay(str(trigger.workflow.id))
                    executed_count += 1

            except Exception as e:
                logger.error(
                    f'Error evaluating trigger for workflow {trigger.workflow.name}: {str(e)}'
                )

        logger.info(f'Scheduled trigger evaluation complete. Executed {executed_count} workflows.')

    except Exception as e:
        logger.error(f'Error in evaluate_scheduled_triggers: {str(e)}', exc_info=True)


@shared_task
def cleanup_old_logs(days=30):
    """
    Clean up old execution logs.

    Args:
        days: Delete execution logs older than this many days
    """
    try:
        cutoff_date = now() - timedelta(days=days)
        deleted_count, _ = ExecutionLog.objects.filter(
            created_at__lt=cutoff_date,
            status__in=['success', 'failed', 'skipped']
        ).delete()

        logger.info(f'Cleaned up {deleted_count} old execution logs.')

    except Exception as e:
        logger.error(f'Error in cleanup_old_logs: {str(e)}', exc_info=True)

