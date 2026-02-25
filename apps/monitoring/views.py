"""
Views for monitoring and health checks.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
import logging

logger = logging.getLogger(__name__)


class HealthCheckView(APIView):
    """
    Health check endpoint to verify API is running.
    GET /api/v1/health/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """Check API health status."""
        from django.db import connections
        from django.db.utils import OperationalError
        from django_celery_results.models import TaskResult

        health_status = {
            'status': 'healthy',
            'timestamp': None,
            'services': {
                'database': 'checking',
                'cache': 'checking',
                'celery': 'checking',
            }
        }

        # Check database
        try:
            db_conn = connections['default']
            db_conn.ensure_connection()
            health_status['services']['database'] = 'ok'
        except OperationalError:
            health_status['services']['database'] = 'error'
            health_status['status'] = 'degraded'
        except Exception as e:
            logger.error(f'Database health check failed: {str(e)}')
            health_status['services']['database'] = 'error'
            health_status['status'] = 'degraded'

        # Check cache
        try:
            from django.core.cache import cache
            cache.set('health_check', 'ok', 10)
            if cache.get('health_check') == 'ok':
                health_status['services']['cache'] = 'ok'
            else:
                health_status['services']['cache'] = 'error'
                health_status['status'] = 'degraded'
        except Exception as e:
            logger.error(f'Cache health check failed: {str(e)}')
            health_status['services']['cache'] = 'error'
            health_status['status'] = 'degraded'

        # Check Celery
        try:
            from celery import current_app
            result = current_app.control.inspect().active()
            if result:
                health_status['services']['celery'] = 'ok'
            else:
                health_status['services']['celery'] = 'warning'
        except Exception as e:
            logger.warning(f'Celery health check failed: {str(e)}')
            health_status['services']['celery'] = 'warning'

        from django.utils.timezone import now
        health_status['timestamp'] = now().isoformat()

        response_status = (
            status.HTTP_200_OK if health_status['status'] == 'healthy'
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )

        return Response(health_status, status=response_status)


class MetricsView(APIView):
    """
    Metrics endpoint for monitoring application performance.
    GET /api/v1/metrics/
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """Get application metrics."""
        from apps.workflows.models import Workflow, ExecutionLog
        from django.db.models import Q, Count
        from django.utils.timezone import now, timedelta

        # Calculate metrics
        last_24h = now() - timedelta(hours=24)

        metrics = {
            'workflows': {
                'total': Workflow.objects.filter(deleted_at__isnull=True).count(),
                'active': Workflow.objects.filter(is_active=True).count(),
                'draft': Workflow.objects.filter(status='draft').count(),
                'published': Workflow.objects.filter(status='published').count(),
            },
            'executions': {
                'total_24h': ExecutionLog.objects.filter(created_at__gte=last_24h).count(),
                'success_24h': ExecutionLog.objects.filter(
                    created_at__gte=last_24h,
                    status='success'
                ).count(),
                'failed_24h': ExecutionLog.objects.filter(
                    created_at__gte=last_24h,
                    status='failed'
                ).count(),
                'pending_24h': ExecutionLog.objects.filter(
                    created_at__gte=last_24h,
                    status='pending'
                ).count(),
            },
            'timestamp': now().isoformat(),
        }

        return Response(metrics, status=status.HTTP_200_OK)

