# Django Automation Engine - README

A production-grade **mini Zapier-style automation backend** built with Django, featuring workflow management, dynamic rule evaluation, background task processing with Celery, and comprehensive audit trails.

## 🚀 Features

### Core Functionality
- ✅ **Workflow Management**: Create, manage, and execute automation workflows
- ✅ **Multiple Trigger Types**: Scheduled (cron), event-based, webhooks, manual
- ✅ **Rule Engine**: Dynamic, deterministic rule evaluation with complex conditions
- ✅ **Action Execution**: Sequential action execution with data chaining
- ✅ **Execution History**: Complete audit trail of all workflow executions

### Technical Features
- ✅ **JWT Authentication**: Secure token-based authentication with refresh tokens
- ✅ **Role-Based Access Control**: Admin, Workflow Manager, Operator roles
- ✅ **Background Tasks**: Celery for asynchronous workflow execution
- ✅ **Scheduled Jobs**: Cron-based workflow triggers via Celery Beat
- ✅ **Retry Logic**: Exponential backoff retry strategy
- ✅ **API Documentation**: Interactive OpenAPI/Swagger docs
- ✅ **Multi-Organization**: Organization-level data isolation
- ✅ **Soft Delete**: Preserve data integrity with soft deletes
- ✅ **Audit Logging**: Immutable audit trails for compliance
- ✅ **Health Checks**: Built-in monitoring endpoints

### Production-Ready
- ✅ **Docker & Compose**: Containerized development and deployment
- ✅ **Nginx**: Reverse proxy with SSL support
- ✅ **PostgreSQL**: Enterprise-grade relational database
- ✅ **Redis**: Caching and message broker
- ✅ **Structured Logging**: JSON-formatted logs for easy parsing
- ✅ **Comprehensive Testing**: Pytest with high code coverage
- ✅ **Security**: CSRF protection, rate limiting, CORS, HTTPS

## 📋 Requirements

- Python 3.11+
- PostgreSQL 13+
- Redis 6.0+
- Docker & Docker Compose (optional)

## 🏗️ Project Structure

```
django-automation-engine/
├── apps/
│   ├── auth/              # User authentication & JWT
│   ├── workflows/         # Workflow management
│   ├── rules/             # Rule engine
│   ├── tasks/             # Background tasks & Celery
│   ├── audit/             # Audit trail tracking
│   └── monitoring/        # Health checks & metrics
├── config/                # Configuration files
├── core/                  # Shared utilities & constants
├── django_automation_engine/  # Django project settings
├── tests/                 # Test suite
├── docker-compose.yml     # Multi-service orchestration
├── Dockerfile             # Docker image definition
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
├── DEVELOPMENT.md         # Development guide
├── ARCHITECTURE.md        # System design & architecture
└── DEPLOYMENT.md          # Production deployment guide
```

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Clone repository
git clone <repo-url>
cd django-automation-engine

# Start all services
docker-compose up -d

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Access application
# API Docs:     http://localhost:8000/api/v1/docs/
# Admin:        http://localhost:8000/admin/
# API Root:     http://localhost:8000/api/v1/
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements-dev.txt

# Setup environment
cp .env.example .env

# Setup database
python manage.py migrate
python manage.py createsuperuser
python manage.py createcachetable

# Start Redis
redis-server

# Run development server
python manage.py runserver

# In separate terminals:
celery -A django_automation_engine worker --loglevel=info
celery -A django_automation_engine beat --loglevel=info
```

## 📚 API Documentation

### Authentication

```bash
# Register
POST /api/v1/auth/register/
{
  "username": "user@example.com",
  "email": "user@example.com",
  "password": "securepassword",
  "password2": "securepassword"
}

# Login
POST /api/v1/auth/login/
{
  "username": "user@example.com",
  "password": "securepassword"
}

# Returns:
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {...}
}
```

### Workflow Management

```bash
# Create workflow
POST /api/v1/workflows/
Authorization: Bearer <access-token>
{
  "name": "Daily Report Workflow",
  "description": "Send daily report email",
  "trigger_type": "scheduled",
  "organization_id": "uuid"
}

# List workflows
GET /api/v1/workflows/
Authorization: Bearer <access-token>

# Get workflow details
GET /api/v1/workflows/{id}/
Authorization: Bearer <access-token>

# Execute workflow manually
POST /api/v1/workflows/{id}/execute/
Authorization: Bearer <access-token>
{
  "input_payload": {"key": "value"}
}

# Get execution history
GET /api/v1/workflows/{id}/executions/
Authorization: Bearer <access-token>
```

### Health & Monitoring

```bash
# Health check
GET /api/v1/health/

# Metrics
GET /api/v1/metrics/
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test file
pytest apps/auth/tests/test_auth.py

# Run in watch mode
pytest-watch
```

## 📖 Documentation

- **[DEVELOPMENT.md](./DEVELOPMENT.md)** - Local setup and development guide
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - System design and architecture
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Production deployment guide
- **API Docs** - Available at `/api/v1/docs/` (Swagger) and `/api/v1/redoc/` (ReDoc)

## 🛠️ Configuration

### Environment Variables

```env
# Django
DEBUG=False
SECRET_KEY=your-secret-key
ENVIRONMENT=production
ALLOWED_HOSTS=example.com,www.example.com

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/automation_engine

# Redis & Cache
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# JWT
JWT_SECRET_KEY=your-jwt-secret
JWT_ACCESS_TOKEN_LIFETIME=900
JWT_REFRESH_TOKEN_LIFETIME=604800

# CORS
CORS_ALLOWED_ORIGINS=https://frontend.example.com

# Logging
LOG_LEVEL=INFO
```

See [.env.example](.env.example) for all available options.

## 🔐 Security Features

- JWT-based authentication with token rotation
- Role-Based Access Control (RBAC)
- Organization-level data isolation
- CSRF protection
- CORS configuration
- Rate limiting (per user, per organization)
- Input validation and sanitization
- SQL injection prevention (Django ORM)
- Secure password hashing
- Token blacklisting on logout
- HTTPS support (via Nginx)

## 📊 Performance

- Database connection pooling
- Redis caching layer
- Async task processing with Celery
- Query optimization (select_related, prefetch_related)
- Pagination support (cursor-based)
- Indexed database fields

## 🚢 Deployment

### Docker Compose
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### AWS, Kubernetes, etc.
See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed deployment guides.

## 🐛 Troubleshooting

### Common Issues

**Database Connection Error**
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env

**Redis Connection Error**
- Ensure Redis is running (`redis-cli ping`)
- Check REDIS_URL in .env

**Celery Tasks Not Running**
- Check Redis broker is running
- Verify CELERY_BROKER_URL
- Run: `celery -A django_automation_engine inspect active`

See [DEVELOPMENT.md](./DEVELOPMENT.md#common-issues) for more troubleshooting.

## 📝 License

Proprietary - All rights reserved

## 🤝 Contributing

Please follow PEP 8 style guide and include tests for all new features.

## 📧 Support

For issues and questions, please create an issue in the repository.

## 🎯 Roadmap

- [ ] WebSocket support for real-time updates
- [ ] Advanced workflow templates
- [ ] Webhook signature verification
- [ ] Custom action plugins
- [ ] Workflow versioning & rollback UI
- [ ] Advanced metrics dashboard
- [ ] GraphQL API
- [ ] AI-powered rule suggestions

---

**Built with ❤️ using Django, Celery, PostgreSQL, and Redis**

