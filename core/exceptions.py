"""
Custom exception classes for the automation engine.
"""

from rest_framework import status
from rest_framework.exceptions import APIException


class AutomationEngineException(Exception):
    """Base exception for the automation engine."""
    pass


class WorkflowNotFound(AutomationEngineException):
    """Raised when a workflow is not found."""
    pass


class RuleNotFound(AutomationEngineException):
    """Raised when a rule is not found."""
    pass


class InvalidRuleDefinition(AutomationEngineException):
    """Raised when a rule definition is invalid."""
    pass


class RuleEvaluationError(AutomationEngineException):
    """Raised when rule evaluation fails."""
    pass


class WorkflowExecutionError(AutomationEngineException):
    """Raised when workflow execution fails."""
    pass


class ActionExecutionError(AutomationEngineException):
    """Raised when action execution fails."""
    pass


class WebhookError(AutomationEngineException):
    """Raised when webhook operations fail."""
    pass


class TaskProcessingError(AutomationEngineException):
    """Raised when async task processing fails."""
    pass


class IDempotencyError(AutomationEngineException):
    """Raised when idempotency validation fails."""
    pass


# DRF API Exceptions

class WorkflowNotFoundAPIException(APIException):
    """API exception for workflow not found."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Workflow not found.'
    default_code = 'workflow_not_found'


class RuleNotFoundAPIException(APIException):
    """API exception for rule not found."""
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'Rule not found.'
    default_code = 'rule_not_found'


class InvalidRuleDefinitionAPIException(APIException):
    """API exception for invalid rule definition."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid rule definition.'
    default_code = 'invalid_rule_definition'


class WorkflowExecutionAPIException(APIException):
    """API exception for workflow execution error."""
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Workflow execution failed.'
    default_code = 'workflow_execution_error'


class UnauthorizedWorkflowAccess(APIException):
    """API exception for unauthorized workflow access."""
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'You do not have permission to access this workflow.'
    default_code = 'unauthorized_workflow_access'


class RateLimitExceeded(APIException):
    """API exception for rate limit exceeded."""
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = 'Rate limit exceeded.'
    default_code = 'rate_limit_exceeded'


class DuplicateRequestException(APIException):
    """API exception for duplicate request (idempotency)."""
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'Duplicate request detected.'
    default_code = 'duplicate_request'

