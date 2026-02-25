 d#!/bin/bash
# Django Automation Engine - Setup Script
# This script automates the initial project setup

set -e

echo "🚀 Django Automation Engine - Setup Script"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if Docker is installed (optional)
if command -v docker &> /dev/null; then
    echo "✅ Docker found: $(docker --version)"
    DOCKER_AVAILABLE=true
else
    echo "⚠️  Docker not found (optional for this setup)"
    DOCKER_AVAILABLE=false
fi

echo ""
echo "📋 Setup Options:"
echo "1. Docker Compose Setup (Recommended)"
echo "2. Local Development Setup"
echo ""
read -p "Select setup option (1 or 2): " SETUP_OPTION

case $SETUP_OPTION in
    1)
        echo ""
        echo "🐳 Setting up Docker Compose..."

        if [ "$DOCKER_AVAILABLE" = false ]; then
            echo "❌ Docker is required for Docker Compose setup"
            exit 1
        fi

        # Copy environment file
        if [ ! -f .env ]; then
            cp .env.example .env
            echo "✅ Created .env file from .env.example"
            echo "⚠️  Review and update .env if needed"
        fi

        echo "🔄 Starting Docker Compose services..."
        docker-compose up -d

        echo "⏳ Waiting for services to start..."
        sleep 10

        echo "✅ Creating superuser..."
        docker-compose exec web python manage.py createsuperuser

        echo ""
        echo "✨ Docker Compose setup complete!"
        echo ""
        echo "📱 Access the application:"
        echo "   API Docs (Swagger): http://localhost:8000/api/v1/docs/"
        echo "   API Docs (ReDoc):   http://localhost:8000/api/v1/redoc/"
        echo "   Django Admin:       http://localhost:8000/admin/"
        echo "   API Root:           http://localhost:8000/api/v1/"
        echo ""
        echo "📚 Useful commands:"
        echo "   View logs:          docker-compose logs -f web"
        echo "   Run shell:          docker-compose exec web python manage.py shell"
        echo "   Run tests:          docker-compose exec web pytest"
        echo "   Stop services:      docker-compose down"
        ;;

    2)
        echo ""
        echo "🛠️  Setting up Local Development Environment..."

        # Check for PostgreSQL
        if ! command -v psql &> /dev/null; then
            echo "❌ PostgreSQL is required for local setup"
            echo "   Install PostgreSQL and try again"
            exit 1
        fi

        echo "✅ PostgreSQL found"

        # Check for Redis
        if ! command -v redis-cli &> /dev/null; then
            echo "⚠️  Redis is recommended. Install it to use Celery features"
        else
            echo "✅ Redis found"
        fi

        echo ""
        echo "📦 Creating virtual environment..."

        if [ ! -d ".venv" ]; then
            python3 -m venv .venv
            echo "✅ Virtual environment created"
        fi

        # Activate virtual environment
        source .venv/bin/activate

        echo "📥 Installing dependencies..."
        pip install -q -r requirements-dev.txt
        echo "✅ Dependencies installed"

        echo ""
        echo "⚙️  Setting up environment variables..."

        if [ ! -f .env ]; then
            cp .env.example .env
            echo "✅ Created .env file"
            echo "⚠️  Update .env with your PostgreSQL credentials"
        fi

        echo ""
        echo "🗄️  Setting up database..."
        python manage.py migrate
        echo "✅ Database migrations complete"

        echo ""
        echo "📝 Creating superuser..."
        python manage.py createsuperuser
        echo "✅ Superuser created"

        echo ""
        echo "💾 Setting up cache table..."
        python manage.py createcachetable
        echo "✅ Cache table created"

        echo ""
        echo "✨ Local development setup complete!"
        echo ""
        echo "🚀 Start the development servers:"
        echo ""
        echo "   Terminal 1 - Django development server:"
        echo "     python manage.py runserver"
        echo ""
        echo "   Terminal 2 - Celery worker:"
        echo "     celery -A django_automation_engine worker --loglevel=info"
        echo ""
        echo "   Terminal 3 - Celery Beat (optional):"
        echo "     celery -A django_automation_engine beat --loglevel=info"
        echo ""
        echo "   Terminal 4 - Redis (if not running as service):"
        echo "     redis-server"
        echo ""
        echo "📱 Then access the application at:"
        echo "   http://localhost:8000/"
        ;;

    *)
        echo "❌ Invalid option. Please select 1 or 2"
        exit 1
        ;;
esac

echo ""
echo "📚 Next Steps:"
echo "   1. Read QUICK_START.md for API examples"
echo "   2. Review DEVELOPMENT.md for detailed guide"
echo "   3. Check ARCHITECTURE.md for system design"
echo "   4. Explore API docs at /api/v1/docs/"
echo ""
echo "✅ Setup complete! Happy coding! 🎉"

