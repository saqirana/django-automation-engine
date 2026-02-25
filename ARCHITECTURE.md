# Django Automation Engine - Architecture & Design

## System Overview

Django Automation Engine is a mini Zapier-style backend system that enables users to create, manage, and execute automation workflows. It combines user authentication, workflow management, dynamic rule evaluation, background task processing, and comprehensive logging.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Frontend (React/Vue)                         │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                    ┌─────────────▼─────────────┐
                    │   API Gateway (Nginx)     │
                    └─────────────┬─────────────┘
                                  │
        ┌─────────────────────────┼─────────────────────────┐
        │                         │                         │
        ▼                         ▼                         ▼
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  Django Web App  │    │  Celery Worker   │    │  Celery Beat     │
│  (REST API)      │    │  (Task Executor) │    │  (Scheduler)     │
└────────┬─────────┘    └──────────────────┘    └──────────────────┘
         │                      │                      │
         └──────────┬───────────┴──────────┬──────────┘
                    │                      │
        ┌───────────▼──────────┐  ┌────────▼──────────┐
        │  PostgreSQL Database │  │  Redis Cache &    │
        │  (Data Persistence)  │  │  Message Broker   │
        └──────────────────────┘  └───────────────────┘
```

## Core Components

### 1. Authentication Module (`apps.auth`)

**Responsibility:** User management and JWT-based authentication

**Key Features:**
- Custom user model with role-based access control (RBAC)
- JWT token generation and refresh
- Token blacklisting for logout functionality
- User profile management
- Multi-organization support

**Models:**
- `CustomUser`: Extended user with roles, organization, preferences
- `TokenBlacklist`: Stores revoked tokens for logout

**API Endpoints:**
- `POST /api/v1/auth/register/` - User registration
- `POST /api/v1/auth/login/` - Login (returns JWT tokens)
- `POST /api/v1/auth/logout/` - Logout (blacklist token)
- `GET /api/v1/auth/profile/` - Get current user profile
- `PATCH /api/v1/auth/profile/` - Update profile
- `POST /api/v1/auth/change-password/` - Change password

### 2. Workflows Module (`apps.workflows`)

**Responsibility:** Core workflow management and execution

**Key Concepts:**
- **Workflow**: Represents an automation workflow with triggers and actions
- **WorkflowVersion**: Tracks workflow changes for versioning and rollback
- **WorkflowTrigger**: Defines how a workflow is triggered (scheduled, event, webhook)
- **WorkflowAction**: Individual action to execute in a workflow
- **ExecutionLog**: Records each workflow execution

**Models:**
- `Workflow`: Main workflow entity
- `WorkflowVersion`: Versioning support
- `WorkflowTrigger`: Trigger configuration
- `WorkflowAction`: Action definition
- `ExecutionLog`: Execution history
- `ActionExecutionLog`: Individual action execution tracking

**Features:**
- Support for multiple trigger types:
  - **Scheduled**: Cron-based triggers
  - **Event**: Event-driven triggers
  - **Webhook**: HTTP webhook triggers
  - **Manual**: User-triggered execution
- Action chaining with data flow between actions
- Retry logic with exponential backoff
- Execution history and audit trails
- Soft delete support

### 3. Rules Engine (`apps.rules`)

**Responsibility:** Dynamic rule evaluation and condition matching

**Key Features:**
- Deterministic rule evaluation (no randomness)
- Support for complex nested conditions
- Multiple comparison operators
- Logical operators (AND, OR, NOT)
- Rule versioning
- Rule evaluation logging

**Models:**
- `Rule`: Rule definition
- `RuleCondition`: Individual conditions
- `RuleEvaluationLog`: Evaluation history

**Supported Operators:**
- Comparison: `==`, `!=`, `>`, `<`, `>=`, `<=`
- Set: `in`, `not_in`
- String: `contains`, `starts_with`, `ends_with`, `regex`

**Example Rule JSON:**
```json
{
  "operator": "AND",
  "conditions": [
    {
      "field": "status",
      "operator": "eq",
      "value": "active"
    },
    {
      "field": "amount",
      "operator": "gt",
      "value": 1000
    }
  ]
}
```

### 4. Tasks Module (`apps.tasks`)

**Responsibility:** Asynchronous task processing using Celery

**Key Features:**
- Async workflow execution
- Scheduled task evaluation
- Background job processing
- Task retry mechanism
- Task logging and monitoring

**Celery Tasks:**
- `execute_workflow()`: Main workflow execution task
- `evaluate_scheduled_triggers()`: Runs every minute
- `cleanup_old_logs()`: Cleanup task (runs daily at 2 AM)

**Task Configuration:**
- Broker: Redis
- Result Backend: Redis
- Concurrency: 4 workers (configurable)
- Time Limit: 5 minutes (hard), 4 minutes (soft)
- Retry: 3 max retries with exponential backoff

### 5. Audit Module (`apps.audit`)

**Responsibility:** Immutable audit trail tracking

**Key Features:**
- Tracks all important actions (create, update, delete, execute)
- Immutable logs (no updates or deletions)
- Organization-level audit trails
- Change tracking (old_values vs new_values)
- IP and user agent logging

**Model:**
- `AuditLog`: Immutable audit trail

### 6. Monitoring Module (`apps.monitoring`)

**Responsibility:** Health checks and application metrics

**Endpoints:**
- `GET /api/v1/health/` - Health check (DB, Cache, Celery status)
- `GET /api/v1/metrics/` - Application metrics

## Data Flow

### Workflow Execution Flow

```
1. Workflow Trigger
   ├─ Scheduled: Celery Beat → evaluate_scheduled_triggers()
   ├─ Event: External system sends event via webhook
   ├─ Webhook: Direct HTTP request to webhook endpoint
   └─ Manual: User triggers via API

2. Rule Evaluation
   ├─ Load workflow and its rules
   ├─ Evaluate conditions against input data
   └─ Log evaluation results

3. Action Execution
   ├─ Fetch workflow actions in order
   ├─ Execute each action
   ├─ Pass output from action to next action
   ├─ Retry on failure (with exponential backoff)
   └─ Log action results

4. Execution Completion
   ├─ Mark execution as success/failed/retrying
   ├─ Log execution duration
   ├─ Update workflow metrics
   └─ Create audit trail
```

### API Request Flow

```
Client Request
    │
    ▼
Nginx Reverse Proxy
    │
    ▼
Django Request Logging Middleware
    │
    ▼
CORS Middleware
    │
    ▼
Authentication (JWT)
    │
    ▼
Permission Checking (RBAC)
    │
    ▼
View/ViewSet Handler
    │
    ├─ Database Query (with select_related/prefetch_related)
    ├─ Business Logic
    └─ Serialization
    │
    ▼
Response Serialization
    │
    ▼
Django Response Handler
    │
    ▼
Client Response (JSON)
```

## Database Schema Highlights

### Key Tables

1. **auth_custom_user**
   - UUID primary key
   - Soft delete support (deleted_at)
   - Organization relationship
   - Role-based access control

2. **workflows_workflow**
   - UUID primary key
   - Organization scoping
   - Soft delete support
   - Versioning support

3. **workflows_execution_log**
   - Complete execution history
   - Status tracking (pending, running, success, failed, retrying)
   - Input/output payload storage
   - Duration tracking

4. **rules_rule**
   - JSON-based rule definition
   - Soft delete support
   - Versioning support

### Indexing Strategy

All frequently queried combinations are indexed:
- `(organization_id, is_active)`
- `(organization_id, created_at)`
- `(status, created_at)`
- `(user_id, created_at)`
- Individual lookup fields

## Security Considerations

### Authentication & Authorization

- JWT tokens with 15-minute access expiry
- Refresh token rotation (7-day lifetime)
- Token blacklisting on logout
- Role-Based Access Control (Admin, Workflow Manager, Operator)
- Organization-level data isolation

### Data Protection

- HTTPS in production (via Nginx)
- CSRF protection enabled
- CORS configured (only specified origins)
- Input validation via Pydantic and DRF serializers
- SQL injection prevention (Django ORM)
- Rate limiting (100 req/min per user, 1000/min per org)

### Infrastructure Security

- Non-root Docker user
- Environment variables for secrets
- PostgreSQL user isolation
- Redis password configuration (recommended)
- Health checks for process monitoring

## Performance Optimizations

### Database Optimization

- Connection pooling (6-hour max age)
- Query optimization with select_related/prefetch_related
- Proper indexing on frequently queried fields
- Pagination (cursor-based for large datasets)

### Caching Strategy

- Redis-based cache (1-hour TTL by default)
- Cache invalidation on data updates
- Workflow definition caching

### Async Processing

- Celery for long-running tasks
- Scheduled task optimization (1-minute intervals)
- Task result expiry (1 hour)
- Dead-letter queue for failed tasks

## Scaling Considerations

### Horizontal Scaling

1. **Web Tier**: Multiple Django instances behind Nginx
2. **Worker Tier**: Multiple Celery workers for parallel task execution
3. **Database Tier**: PostgreSQL replication/clustering
4. **Cache Tier**: Redis Sentinel for high availability

### Vertical Scaling

- Increase Celery worker concurrency
- Increase Gunicorn worker count
- Increase database connection pool size

## Deployment Modes

### Development

- SQLite or PostgreSQL
- Synchronous execution
- Debug toolbar enabled
- File-based logging

### Production

- PostgreSQL (required)
- Celery asynchronous execution
- Gunicorn with multiple workers
- Nginx reverse proxy
- Centralized logging (ELK, CloudWatch, etc.)
- Health checks and monitoring

## Technology Stack

- **Framework**: Django 6.0
- **API**: Django REST Framework 3.14
- **Authentication**: JWT (SimpleJWT)
- **Database**: PostgreSQL 13+
- **Cache/Broker**: Redis 6.0+
- **Task Queue**: Celery 5.3
- **Web Server**: Gunicorn + Nginx
- **API Docs**: drf-spectacular (OpenAPI 3.0)
- **Logging**: Python JSON logger
- **Testing**: Pytest + Factory Boy

## Future Enhancements

1. **Real-time Updates**: WebSocket support via Django Channels
2. **Advanced Scheduling**: APScheduler integration
3. **Workflow Templates**: Pre-built workflow templates
4. **Webhook Signatures**: HMAC-based webhook signing
5. **Advanced Filtering**: GraphQL API option
6. **Metrics Dashboard**: Custom metrics and dashboards
7. **Plugin System**: Custom action/trigger plugins
8. **AI-Powered Rules**: ML-based rule suggestions

