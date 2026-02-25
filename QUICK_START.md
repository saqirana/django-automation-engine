# Django Automation Engine - Quick Start Guide

## ⚡ 5-Minute Setup

### Prerequisites
- Docker & Docker Compose installed
- Git installed

### Step 1: Clone and Configure

```bash
cd django-automation-engine
cp .env.example .env
```

### Step 2: Start with Docker Compose

```bash
docker-compose up -d
```

This automatically:
- ✅ Runs migrations
- ✅ Creates cache table
- ✅ Starts all services
- ✅ Initializes database

### Step 3: Create Admin User

```bash
docker-compose exec web python manage.py createsuperuser
# Follow prompts to create admin user
```

### Step 4: Access Application

Open your browser:

- **API Docs (Swagger):** http://localhost:8000/api/v1/docs/
- **API Docs (ReDoc):** http://localhost:8000/api/v1/redoc/
- **Django Admin:** http://localhost:8000/admin/
- **API Root:** http://localhost:8000/api/v1/

## 📱 First API Calls

### 1. Register User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "email": "john@example.com",
    "password": "SecurePass123!",
    "password2": "SecurePass123!"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john",
    "password": "SecurePass123!"
  }'
```

Response includes `access` and `refresh` tokens. Copy the `access` token.

### 3. Use Access Token

```bash
export TOKEN="<your-access-token>"

# Get profile
curl -X GET http://localhost:8000/api/v1/auth/profile/ \
  -H "Authorization: Bearer $TOKEN"

# Check health
curl http://localhost:8000/api/v1/health/

# Get metrics
curl http://localhost:8000/api/v1/metrics/
```

## 🛠️ Local Development Setup

### Without Docker

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Configure environment
cp .env.example .env
# Edit .env if needed

# Setup database (requires PostgreSQL running)
python manage.py migrate
python manage.py createsuperuser
python manage.py createcachetable

# Start servers in separate terminals:

# Terminal 1: Django development server
python manage.py runserver

# Terminal 2: Redis (if not running)
redis-server

# Terminal 3: Celery worker
celery -A django_automation_engine worker --loglevel=info

# Terminal 4: Celery Beat (for scheduled tasks)
celery -A django_automation_engine beat --loglevel=info
```

## 📚 API Documentation

The API documentation is available at:
- **Swagger UI:** http://localhost:8000/api/v1/docs/
- **ReDoc:** http://localhost:8000/api/v1/redoc/

### Available Endpoints

#### Authentication
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - Login and get JWT tokens
- `POST /api/v1/auth/logout/` - Logout (blacklist token)
- `GET /api/v1/auth/profile/` - Get current user profile
- `PATCH /api/v1/auth/profile/` - Update user profile
- `POST /api/v1/auth/change-password/` - Change password

#### Monitoring
- `GET /api/v1/health/` - Health check
- `GET /api/v1/metrics/` - Application metrics

## 🧪 Running Tests

```bash
# Run all tests
docker-compose exec web pytest

# Run with coverage
docker-compose exec web pytest --cov=apps --cov-report=html

# Run specific test
docker-compose exec web pytest apps/auth/tests/ -v
```

## 📖 Documentation

- **[DEVELOPMENT.md](./DEVELOPMENT.md)** - Detailed development guide
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - System architecture
- **[DEPLOYMENT.md](./DEPLOYMENT.md)** - Production deployment
- **[README.md](./README.md)** - Full project overview

## 🐛 Common Commands

```bash
# View logs
docker-compose logs -f web

# Run Django shell
docker-compose exec web python manage.py shell

# Run migrations
docker-compose exec web python manage.py migrate

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput

# Backup database
docker-compose exec db pg_dump -U automation_user automation_engine > backup.sql

# Stop all services
docker-compose down

# Stop and remove all data
docker-compose down -v
```

## 🚀 Next Steps

1. **Read the API docs** at http://localhost:8000/api/v1/docs/
2. **Create your first workflow** (endpoint to be added)
3. **Define automation rules** (endpoint to be added)
4. **Setup scheduled triggers** (endpoint to be added)
5. **Monitor executions** via the API

## 📦 Project Structure Overview

```
apps/
├── auth/          # User management & JWT auth
├── workflows/     # Workflow management
├── rules/         # Rule engine
├── tasks/         # Background tasks
├── audit/         # Audit trails
└── monitoring/    # Health & metrics

config/           # Configuration files
core/             # Shared utilities
tests/            # Test suite
```

## 🔐 Security Notes

- Default credentials are for development only
- Generate new `SECRET_KEY` for production
- Use strong passwords
- Enable HTTPS in production
- Configure proper CORS origins
- Keep dependencies updated

## 📞 Support

For detailed information, see:
- Development guide: [DEVELOPMENT.md](./DEVELOPMENT.md)
- Architecture: [ARCHITECTURE.md](./ARCHITECTURE.md)
- Deployment: [DEPLOYMENT.md](./DEPLOYMENT.md)

---

**That's it! You're ready to build automation workflows! 🎉**

