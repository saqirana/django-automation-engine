"""
URL configuration for monitoring endpoints.
"""

from django.urls import path
from apps.monitoring.views import HealthCheckView, MetricsView

app_name = 'monitoring'

urlpatterns = [
    path('health/', HealthCheckView.as_view(), name='health_check'),
    path('metrics/', MetricsView.as_view(), name='metrics'),
]

