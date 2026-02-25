"""
Celery configuration for the Django Automation Engine.
"""

import os
from celery.schedules import crontab

# Broker and Backend settings
broker_url = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/1')
result_backend = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/2')

# Timezone settings
timezone = os.environ.get('CELERY_TIMEZONE', 'UTC')
enable_utc = os.environ.get('CELERY_ENABLE_UTC', 'True') == 'True'

# Task settings
task_track_started = os.environ.get('CELERY_TASK_TRACK_STARTED', 'True') == 'True'
task_time_limit = int(os.environ.get('CELERY_TASK_TIME_LIMIT', '300'))
task_soft_time_limit = int(os.environ.get('CELERY_TASK_SOFT_TIME_LIMIT', '240'))

# Worker settings
worker_prefetch_multiplier = 1
worker_max_tasks_per_child = 1000

# Task Execution settings
task_acks_late = True
task_reject_on_worker_lost = True
task_default_retry_delay = 60
task_max_retries = 3

# Results settings
result_expires = 3600  # 1 hour
result_extended = True

# Beat schedule
beat_schedule = {
    'evaluate-scheduled-triggers': {
        'task': 'apps.tasks.tasks.evaluate_scheduled_triggers',
        'schedule': crontab(minute='*'),  # Run every minute
    },
    'cleanup-old-logs': {
        'task': 'apps.tasks.tasks.cleanup_old_logs',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2 AM
    },
}

# Serialization
task_serializer = 'json'
accept_content = ['json']
result_serializer = 'json'

