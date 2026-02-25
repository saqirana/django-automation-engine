# Django Automation Engine - Deployment Guide

## Prerequisites

- Docker & Docker Compose
- AWS Account (for cloud deployment) or VPS
- Domain name
- SSL certificate (Let's Encrypt recommended)

## Deployment Options

## Option 1: Docker Compose (Recommended for Small-Medium Scale)

### 1. Server Setup

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

### 2. Prepare Application

```bash
# Clone repository
git clone <your-repo-url>
cd django-automation-engine

# Create production .env file
cp .env.example .env
# Edit .env with production settings:
# - DEBUG=False
# - Generate new SECRET_KEY
# - Set secure database URL
# - Set secure Redis URL
# - Update ALLOWED_HOSTS
```

### 3. Generate Secrets

```bash
# Generate a new SECRET_KEY
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Generate JWT secret
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Start Services

```bash
# Create production docker-compose file
cp docker-compose.yml docker-compose.prod.yml

# Edit docker-compose.prod.yml to update:
# - Remove debug toolbar
# - Update database credentials
# - Configure SSL/HTTPS
# - Set production environment variables

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Check logs
docker-compose -f docker-compose.prod.yml logs -f
```

### 5. Initialize Database

```bash
# Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Create superuser
docker-compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

## Option 2: AWS ECS (Recommended for Enterprise)

### 1. Build and Push Docker Image

```bash
# Build image
docker build -t automation-engine:latest .

# Tag for ECR
docker tag automation-engine:latest <aws-account-id>.dkr.ecr.<region>.amazonaws.com/automation-engine:latest

# Push to ECR
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <aws-account-id>.dkr.ecr.<region>.amazonaws.com
docker push <aws-account-id>.dkr.ecr.<region>.amazonaws.com/automation-engine:latest
```

### 2. Create ECS Cluster

```bash
# Create cluster
aws ecs create-cluster --cluster-name automation-engine-cluster --region <region>

# Register task definition (see ecs-task-definition.json)
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json --region <region>

# Create service
aws ecs create-service \
  --cluster automation-engine-cluster \
  --service-name automation-engine-service \
  --task-definition automation-engine:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --region <region>
```

### 3. Setup RDS Database

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier automation-engine-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username postgres \
  --master-user-password <password> \
  --allocated-storage 100 \
  --region <region>

# Wait for instance to be available
aws rds describe-db-instances --db-instance-identifier automation-engine-db
```

### 4. Setup ElastiCache for Redis

```bash
# Create Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id automation-engine-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --region <region>
```

## Option 3: Kubernetes (for Large Scale)

### 1. Create Kubernetes Manifests

**deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: automation-engine-web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: automation-engine
  template:
    metadata:
      labels:
        app: automation-engine
    spec:
      containers:
      - name: web
        image: <registry>/automation-engine:latest
        ports:
        - containerPort: 8000
        env:
        - name: DEBUG
          value: "False"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: automation-engine-secrets
              key: database-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1024Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /api/v1/health/
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health/
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
```

### 2. Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace automation-engine

# Create secrets
kubectl create secret generic automation-engine-secrets \
  --from-literal=database-url=<db-url> \
  --from-literal=redis-url=<redis-url> \
  -n automation-engine

# Deploy
kubectl apply -f deployment.yaml -n automation-engine

# Expose service
kubectl expose deployment automation-engine-web \
  --type=LoadBalancer \
  --port=80 \
  --target-port=8000 \
  -n automation-engine
```

## HTTPS/SSL Configuration

### Using Nginx and Let's Encrypt

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update Nginx config
sudo nano /etc/nginx/sites-available/automation-engine

# Add SSL configuration:
server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Rest of config...
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# Reload Nginx
sudo systemctl reload nginx

# Auto-renew certificates
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

## Monitoring & Maintenance

### Application Monitoring

```bash
# Monitor container resources
docker stats

# Monitor logs
docker-compose -f docker-compose.prod.yml logs -f --tail=100
```

### Database Backups

```bash
# Backup PostgreSQL
docker-compose -f docker-compose.prod.yml exec db pg_dump \
  -U automation_user automation_engine > backup.sql

# Restore from backup
cat backup.sql | docker-compose -f docker-compose.prod.yml exec -T db psql \
  -U automation_user automation_engine
```

### Log Rotation

```bash
# Configure Docker log rotation in /etc/docker/daemon.json:
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "100m",
    "max-file": "10"
  }
}
```

## Performance Tuning

### Database

```sql
-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM workflows_workflow;

-- Create indexes
CREATE INDEX idx_workflow_org_active ON workflows_workflow(organization_id, is_active);
```

### Celery

```bash
# Increase worker concurrency
celery -A django_automation_engine worker --concurrency=8

# Monitor tasks
celery -A django_automation_engine inspect active
celery -A django_automation_engine inspect stats
```

### Nginx

```conf
# Increase worker connections
events {
    worker_connections 2048;
}

# Enable gzip compression
gzip on;
gzip_types text/plain text/css application/json;
```

## Health Checks & Alerts

### Monitoring Tools

1. **Prometheus** for metrics collection
2. **Grafana** for visualization
3. **AlertManager** for alerts
4. **ELK Stack** for log aggregation

### Key Metrics to Monitor

- API response time
- Database query time
- Celery task execution time
- Error rates
- Queue depth
- Memory/CPU usage
- Disk space

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs <container-id>

# Inspect container
docker inspect <container-id>

# Rebuild image
docker-compose build --no-cache
```

### Database Connection Error

```bash
# Test connection
docker-compose exec web python manage.py dbshell

# Check environment variables
docker-compose config | grep DATABASE_URL
```

### Celery Tasks Not Running

```bash
# Check Celery worker
docker-compose logs celery

# Inspect active tasks
docker-compose exec celery celery -A django_automation_engine inspect active

# Inspect scheduled tasks
docker-compose exec celery celery -A django_automation_engine inspect scheduled
```

## Production Checklist

- [ ] Change `DEBUG=False`
- [ ] Generate new `SECRET_KEY`
- [ ] Update `ALLOWED_HOSTS`
- [ ] Configure PostgreSQL with strong password
- [ ] Setup Redis authentication
- [ ] Enable HTTPS with valid certificate
- [ ] Configure backups (daily automated backups)
- [ ] Setup monitoring and alerts
- [ ] Configure log aggregation
- [ ] Setup database connection pooling
- [ ] Enable CORS only for trusted origins
- [ ] Configure rate limiting
- [ ] Setup health checks
- [ ] Plan for disaster recovery
- [ ] Document deployment procedure
- [ ] Setup CI/CD pipeline

## Rollback Procedure

```bash
# Stop current deployment
docker-compose -f docker-compose.prod.yml down

# Restore previous version
git checkout <previous-commit>

# Start previous version
docker-compose -f docker-compose.prod.yml up -d

# Verify
curl https://yourdomain.com/api/v1/health/
```

## Support & Resources

- [Django Deployment Documentation](https://docs.djangoproject.com/en/6.0/howto/deployment/)
- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [PostgreSQL Backup & Recovery](https://www.postgresql.org/docs/current/backup.html)
- [Celery in Production](https://docs.celeryproject.io/en/stable/userguide/deployment.html)

