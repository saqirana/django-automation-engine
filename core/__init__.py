"""
Constants and enums for the automation engine.
"""

from enum import Enum, TextChoices


class UserRole(TextChoices):
    """User roles for role-based access control."""
    ADMIN = 'admin', 'Admin'
    WORKFLOW_MANAGER = 'workflow_manager', 'Workflow Manager'
    OPERATOR = 'operator', 'Operator'


class WorkflowTriggerType(TextChoices):
    """Types of workflow triggers."""
    SCHEDULED = 'scheduled', 'Scheduled (Cron-based)'
    EVENT = 'event', 'Event-based'
    WEBHOOK = 'webhook', 'Webhook'
    MANUAL = 'manual', 'Manual Trigger'


class WorkflowStatus(TextChoices):
    """Status of a workflow."""
    DRAFT = 'draft', 'Draft'
    PUBLISHED = 'published', 'Published'
    ARCHIVED = 'archived', 'Archived'


class ExecutionStatus(TextChoices):
    """Status of a workflow execution."""
    PENDING = 'pending', 'Pending'
    RUNNING = 'running', 'Running'
    SUCCESS = 'success', 'Success'
    FAILED = 'failed', 'Failed'
    RETRYING = 'retrying', 'Retrying'
    SKIPPED = 'skipped', 'Skipped'


class ActionType(TextChoices):
    """Types of actions in a workflow."""
    HTTP_REQUEST = 'http_request', 'HTTP Request'
    SCRIPT = 'script', 'Script Execution'
    EMAIL = 'email', 'Send Email'
    LOG = 'log', 'Log Entry'
    WEBHOOK = 'webhook', 'Webhook'
    CONDITION = 'condition', 'Conditional'


class RuleOperator(TextChoices):
    """Operators for rule conditions."""
    EQUALS = 'eq', 'Equals'
    NOT_EQUALS = 'ne', 'Not Equals'
    GREATER_THAN = 'gt', 'Greater Than'
    LESS_THAN = 'lt', 'Less Than'
    GREATER_EQUAL = 'gte', 'Greater or Equal'
    LESS_EQUAL = 'lte', 'Less or Equal'
    IN = 'in', 'In'
    NOT_IN = 'not_in', 'Not In'
    CONTAINS = 'contains', 'Contains'
    NOT_CONTAINS = 'not_contains', 'Does Not Contain'
    STARTS_WITH = 'starts_with', 'Starts With'
    ENDS_WITH = 'ends_with', 'Ends With'
    REGEX = 'regex', 'Matches Regex'


class LogicalOperator(TextChoices):
    """Logical operators for combining conditions."""
    AND = 'AND', 'AND'
    OR = 'OR', 'OR'
    NOT = 'NOT', 'NOT'


class RetryStrategy(TextChoices):
    """Retry strategies for failed tasks."""
    EXPONENTIAL_BACKOFF = 'exponential', 'Exponential Backoff'
    LINEAR_BACKOFF = 'linear', 'Linear Backoff'
    FIXED_DELAY = 'fixed', 'Fixed Delay'
    NO_RETRY = 'none', 'No Retry'


class AuditAction(TextChoices):
    """Types of audit actions."""
    CREATE = 'create', 'Create'
    UPDATE = 'update', 'Update'
    DELETE = 'delete', 'Delete'
    RESTORE = 'restore', 'Restore'
    PUBLISH = 'publish', 'Publish'
    EXECUTE = 'execute', 'Execute'
    LOGIN = 'login', 'Login'
    LOGOUT = 'logout', 'Logout'


# Default values
DEFAULT_TASK_TIMEOUT = 300  # 5 minutes in seconds
DEFAULT_TASK_SOFT_TIMEOUT = 240  # 4 minutes in seconds
DEFAULT_RETRY_MAX_ATTEMPTS = 3
DEFAULT_RETRY_INITIAL_DELAY = 60  # seconds
DEFAULT_WEBHOOK_TIMEOUT = 10  # seconds
DEFAULT_RULE_EVALUATION_TIMEOUT = 30  # seconds

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# JWT Configuration
JWT_ACCESS_TOKEN_LIFETIME_SECONDS = int(900)  # 15 minutes
JWT_REFRESH_TOKEN_LIFETIME_SECONDS = int(604800)  # 7 days

# Rate Limiting
RATE_LIMIT_USER = '100/m'
RATE_LIMIT_ORG = '10000/m'
RATE_LIMIT_WEBHOOK = '1000/m'

# Cache TTLs
CACHE_TTL_RULES = 3600  # 1 hour
CACHE_TTL_PERMISSIONS = 1800  # 30 minutes
CACHE_TTL_WORKFLOWS = 3600  # 1 hour

# Idempotency
IDEMPOTENCY_KEY_TTL = 86400  # 24 hours

# Log cleanup (days)
LOG_RETENTION_DAYS = 30

# Webhook retry settings
WEBHOOK_MAX_RETRIES = 3
WEBHOOK_INITIAL_RETRY_DELAY = 60

# Soft delete settings
SOFT_DELETE_CASCADE = True

