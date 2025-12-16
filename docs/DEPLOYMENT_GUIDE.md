# Deployment Guide - Agentic Cybersecurity Assistant

## Prerequisites

- Docker and Docker Compose (recommended)
- Python 3.9+ (for local deployment)
- OpenAI API key
- 2GB RAM minimum
- 5GB disk space for vector database

## Local Deployment

### Step 1: Clone and Setup

```bash
# Clone repository
git clone <repository-url>
cd cybersecurity-assistant

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp backend/.env.example backend/.env

# Edit .env with your configuration
nano backend/.env
```

**Required Variables**:
```env
OPENAI_API_KEY=sk-...your-key-here...
LLM_MODEL=gpt-4-turbo
VECTOR_DB_TYPE=chroma
```

### Step 3: Initialize Knowledge Base

```bash
cd backend
python -c "from rag_system import initialize_knowledge_base; kb = initialize_knowledge_base(); print('Knowledge base initialized')"
```

### Step 4: Start Backend Server

```bash
cd backend
python main.py
```

Server will start at `http://localhost:8000`

### Step 5: Serve Frontend

```bash
cd frontend
python -m http.server 8080
```

Access dashboard at `http://localhost:8080`

## Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY backend/ .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["python", "main.py"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - LLM_MODEL=gpt-4-turbo
      - VECTOR_DB_TYPE=chroma
      - API_HOST=0.0.0.0
      - API_PORT=8000
      - DEBUG=False
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./frontend:/usr/share/nginx/html:ro
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - backend
    restart: unless-stopped
```

### nginx.conf

```nginx
events {
    worker_connections 1024;
}

http {
    server {
        listen 80;
        server_name _;

        root /usr/share/nginx/html;
        index index.html;

        # Serve static files
        location / {
            try_files $uri $uri/ =404;
        }

        # Proxy API requests
        location /api/ {
            proxy_pass http://backend:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Proxy health checks
        location /health {
            proxy_pass http://backend:8000;
        }
    }
}
```

### Deploy with Docker Compose

```bash
# Set environment variables
export OPENAI_API_KEY=sk-...your-key...

# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

## Cloud Deployment

### AWS Deployment (ECS)

#### 1. Create ECR Repository

```bash
aws ecr create-repository --repository-name cybersecurity-assistant
```

#### 2. Build and Push Docker Image

```bash
# Build image
docker build -t cybersecurity-assistant:latest .

# Tag image
docker tag cybersecurity-assistant:latest \
  <account-id>.dkr.ecr.<region>.amazonaws.com/cybersecurity-assistant:latest

# Push to ECR
aws ecr get-login-password --region <region> | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/cybersecurity-assistant:latest
```

#### 3. Create ECS Task Definition

```json
{
  "family": "cybersecurity-assistant",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<account-id>.dkr.ecr.<region>.amazonaws.com/cybersecurity-assistant:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "hostPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "API_HOST",
          "value": "0.0.0.0"
        },
        {
          "name": "API_PORT",
          "value": "8000"
        }
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:<region>:<account-id>:secret:openai-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/cybersecurity-assistant",
          "awslogs-region": "<region>",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### 4. Create ECS Service

```bash
aws ecs create-service \
  --cluster cybersecurity-cluster \
  --service-name cybersecurity-assistant \
  --task-definition cybersecurity-assistant \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Google Cloud Run Deployment

```bash
# Build and push
gcloud builds submit --tag gcr.io/<project-id>/cybersecurity-assistant

# Deploy
gcloud run deploy cybersecurity-assistant \
  --image gcr.io/<project-id>/cybersecurity-assistant \
  --platform managed \
  --region us-central1 \
  --memory 2Gi \
  --cpu 1 \
  --set-env-vars OPENAI_API_KEY=sk-... \
  --allow-unauthenticated
```

### Heroku Deployment

```bash
# Create Procfile
echo "web: cd backend && python main.py" > Procfile

# Create app
heroku create cybersecurity-assistant

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-...

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

## Production Checklist

### Security

- [ ] Enable HTTPS/SSL certificates
- [ ] Configure API authentication (API keys or OAuth)
- [ ] Implement rate limiting
- [ ] Set up Web Application Firewall (WAF)
- [ ] Enable CORS restrictions
- [ ] Implement request signing
- [ ] Rotate API keys regularly
- [ ] Encrypt sensitive data at rest

### Performance

- [ ] Set up CDN for frontend assets
- [ ] Configure caching headers
- [ ] Implement database query optimization
- [ ] Set up load balancing
- [ ] Configure auto-scaling policies
- [ ] Monitor response times
- [ ] Optimize vector database indexes

### Monitoring & Logging

- [ ] Set up centralized logging (ELK, CloudWatch)
- [ ] Configure application monitoring (New Relic, DataDog)
- [ ] Set up alerting for errors and performance
- [ ] Create dashboards for key metrics
- [ ] Enable audit logging
- [ ] Set up log retention policies
- [ ] Configure error tracking (Sentry)

### Backup & Disaster Recovery

- [ ] Set up automated backups for vector database
- [ ] Test backup restoration
- [ ] Document recovery procedures
- [ ] Set up cross-region replication
- [ ] Configure failover mechanisms
- [ ] Document RTO and RPO targets

### Compliance

- [ ] Document data retention policies
- [ ] Implement GDPR compliance (if applicable)
- [ ] Set up compliance monitoring
- [ ] Document security policies
- [ ] Conduct security audit
- [ ] Implement access controls
- [ ] Set up compliance reporting

## Scaling Strategies

### Horizontal Scaling

```yaml
# Docker Compose with multiple instances
services:
  backend-1:
    # ... backend config ...
    ports:
      - "8001:8000"
  
  backend-2:
    # ... backend config ...
    ports:
      - "8002:8000"

  nginx:
    # Load balancer configuration
```

### Vertical Scaling

```bash
# Increase container resources
docker update --cpus 2 --memory 4g container-id
```

### Database Scaling

```python
# Use FAISS for distributed indexing
# Or migrate to managed vector database (Pinecone, Weaviate)
```

## Monitoring

### Key Metrics

```python
# Prometheus metrics
from prometheus_client import Counter, Histogram

analysis_counter = Counter('analyses_total', 'Total analyses', ['type'])
analysis_duration = Histogram('analysis_duration_seconds', 'Analysis duration')
error_counter = Counter('errors_total', 'Total errors', ['type'])
```

### Health Checks

```bash
# Check backend health
curl http://localhost:8000/health

# Check API responsiveness
curl http://localhost:8000/api/stats

# Check knowledge base
curl "http://localhost:8000/api/knowledge-base/search?query=test&limit=1"
```

## Troubleshooting

### Common Issues

#### 1. OpenAI API Errors

**Error**: `Invalid API key`
- Verify API key is correct
- Check API key has proper permissions
- Ensure API key is not expired

**Error**: `Rate limit exceeded`
- Implement exponential backoff
- Reduce concurrent requests
- Upgrade API tier

#### 2. Vector Database Issues

**Error**: `Vector database connection failed`
- Check database file permissions
- Verify disk space availability
- Check database configuration

**Error**: `Embedding generation failed`
- Verify OpenAI API connectivity
- Check embedding model availability
- Review error logs

#### 3. Performance Issues

**Slow analysis**:
- Reduce knowledge base query limit
- Optimize LLM model selection
- Implement caching layer

**High memory usage**:
- Reduce batch size
- Implement streaming responses
- Use smaller embedding model

## Maintenance

### Regular Tasks

```bash
# Daily
- Monitor error logs
- Check API response times
- Verify backup completion

# Weekly
- Review performance metrics
- Update security patches
- Test disaster recovery

# Monthly
- Optimize database indexes
- Review and rotate API keys
- Update dependencies
- Conduct security audit
```

### Backup Strategy

```bash
# Backup vector database
cp -r data/vector_db data/vector_db.backup.$(date +%Y%m%d)

# Backup configuration
cp backend/.env backend/.env.backup.$(date +%Y%m%d)

# Automated backup (cron)
0 2 * * * /path/to/backup-script.sh
```

## Rollback Procedures

```bash
# Docker rollback
docker-compose down
docker-compose up -d  # Uses previous image

# Kubernetes rollback
kubectl rollout history deployment/cybersecurity-assistant
kubectl rollout undo deployment/cybersecurity-assistant --to-revision=1

# Database rollback
cp data/vector_db.backup.20240115 data/vector_db
```

## Performance Tuning

### LLM Optimization

```python
# Use faster model for quick analysis
LLM_MODEL=gpt-3.5-turbo  # Faster, cheaper

# Reduce temperature for consistency
temperature=0.2

# Limit token generation
max_tokens=500
```

### Vector Database Optimization

```python
# FAISS index optimization
index = faiss.IndexIVFFlat(quantizer, nlist=100)

# Chroma batch operations
vector_store.add_documents(batch_docs)
```

## Security Hardening

### API Security

```python
# Add authentication
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/api/analyze/file")
async def analyze_file(file: UploadFile, credentials: HTTPAuthCredentials = Depends(security)):
    # Verify credentials
    pass
```

### Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/analyze/file")
@limiter.limit("10/minute")
async def analyze_file(request: Request, file: UploadFile):
    pass
```

## Support and Resources

- **Documentation**: See `/docs` directory
- **API Reference**: `http://localhost:8000/docs`
- **Issues**: GitHub Issues
- **Community**: Discord/Slack channels

---

**Last Updated**: January 2024
