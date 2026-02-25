"""
Tests for monitoring endpoints.
"""

import pytest
from rest_framework import status


@pytest.mark.django_db
class TestHealthCheckView:
    """Test health check endpoint."""

    def test_health_check_success(self, api_client):
        """Test health check endpoint."""
        response = api_client.get('/api/v1/health/')

        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] in ['healthy', 'degraded', 'unhealthy']
        assert 'services' in response.data
        assert 'timestamp' in response.data
        assert 'database' in response.data['services']
        assert 'cache' in response.data['services']
        assert 'celery' in response.data['services']


@pytest.mark.django_db
class TestMetricsView:
    """Test metrics endpoint."""

    def test_metrics_success(self, api_client):
        """Test metrics endpoint."""
        response = api_client.get('/api/v1/metrics/')

        assert response.status_code == status.HTTP_200_OK
        assert 'workflows' in response.data
        assert 'executions' in response.data
        assert 'timestamp' in response.data
        assert 'total' in response.data['workflows']
        assert 'active' in response.data['workflows']

