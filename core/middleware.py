"""
Custom middleware for logging and request tracking.
"""

import logging
import uuid
import json
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """Middleware for logging HTTP requests and responses."""

    def process_request(self, request):
        """Log incoming requests."""
        # Add correlation ID for request tracking
        request.correlation_id = str(uuid.uuid4())
        request.start_time = None

        # Log request details
        logger.info(
            'HTTP Request',
            extra={
                'correlation_id': request.correlation_id,
                'method': request.method,
                'path': request.path,
                'remote_addr': self.get_client_ip(request),
                'user': request.user.username if request.user.is_authenticated else 'anonymous',
            }
        )

        return None

    def process_response(self, request, response):
        """Log response details."""
        logger.info(
            'HTTP Response',
            extra={
                'correlation_id': getattr(request, 'correlation_id', 'N/A'),
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'content_type': response.get('content-type', 'N/A'),
            }
        )
        return response

    def process_exception(self, request, exception):
        """Log exceptions."""
        logger.error(
            'HTTP Exception',
            exc_info=True,
            extra={
                'correlation_id': getattr(request, 'correlation_id', 'N/A'),
                'method': request.method,
                'path': request.path,
                'exception_type': type(exception).__name__,
            }
        )
        return None

    @staticmethod
    def get_client_ip(request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

