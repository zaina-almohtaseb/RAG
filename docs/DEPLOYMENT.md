# Deployment Guide

## Production Deployment

### Option 1: Docker Deployment

#### 1. Create Dockerfile

**Backend Dockerfile** (`server/Dockerfile`):
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create kb directory
RUN mkdir -p kb

# Expose port
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile** (`client/Dockerfile`):
```dockerfile
FROM nginx:alpine

# Copy static files
COPY . /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
```

**Docker Compose** (`docker-compose.yml`):
```yaml
version: '3.8'

services:
  backend:
    build: ./server
    ports:
      - "8000:8000"
    volumes:
      - ./server/kb:/app/kb
    environment:
      - PYTHONPATH=/app
    restart: unless-stopped

  frontend:
    build: ./client
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

  # Optional: Add nginx reverse proxy
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
    restart: unless-stopped
```

#### 2. Build and Run
```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

---

### Option 2: Traditional Server Deployment

#### 1. Server Setup (Ubuntu/CentOS)

**Install Python and dependencies:**
```bash
# Ubuntu
sudo apt update
sudo apt install python3 python3-pip python3-venv nginx

# CentOS
sudo yum update
sudo yum install python3 python3-pip nginx
```

**Create application user:**
```bash
sudo useradd -m -s /bin/bash ragapp
sudo su - ragapp
```

**Deploy application:**
```bash
# Clone/upload your application
git clone <your-repo> /home/ragapp/RAG-App
cd /home/ragapp/RAG-App

# Setup backend
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Create systemd service
sudo vim /etc/systemd/system/ragapp.service
```

**Systemd service file** (`/etc/systemd/system/ragapp.service`):
```ini
[Unit]
Description=Arabic RAG Application
After=network.target

[Service]
Type=exec
User=ragapp
Group=ragapp
WorkingDirectory=/home/ragapp/RAG-App/server
Environment=PATH=/home/ragapp/RAG-App/server/.venv/bin
ExecStart=/home/ragapp/RAG-App/server/.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

**Start service:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable ragapp
sudo systemctl start ragapp
sudo systemctl status ragapp
```

#### 2. Nginx Configuration

**Create nginx site** (`/etc/nginx/sites-available/ragapp`):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /home/ragapp/RAG-App/client;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Handle large file uploads
        client_max_body_size 100M;
    }
}
```

**Enable site:**
```bash
sudo ln -s /etc/nginx/sites-available/ragapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

### Option 3: Cloud Platform Deployment

#### AWS Deployment

**1. EC2 Instance:**
- Launch Ubuntu 20.04 LTS instance (t3.medium or larger)
- Configure security groups (ports 22, 80, 443, 8000)
- Follow traditional server deployment steps

**2. Application Load Balancer:**
```yaml
# ALB configuration
- Target Group: Backend (port 8000)
- Listener: HTTP/HTTPS → Target Group
- Health Check: /health endpoint
```

**3. S3 for Static Files:**
```bash
# Upload frontend files to S3
aws s3 sync client/ s3://your-bucket-name/

# Configure S3 static website hosting
aws s3 website s3://your-bucket-name/ \
  --index-document index.html
```

#### Google Cloud Platform

**1. Compute Engine:**
```bash
# Create VM instance
gcloud compute instances create ragapp-vm \
  --machine-type=e2-standard-2 \
  --image-family=ubuntu-2004-lts \
  --image-project=ubuntu-os-cloud

# Setup application (follow traditional deployment)
```

**2. Cloud Run (Containerized):**
```bash
# Build and push container
docker build -t gcr.io/PROJECT-ID/ragapp-backend ./server
docker push gcr.io/PROJECT-ID/ragapp-backend

# Deploy to Cloud Run
gcloud run deploy ragapp-backend \
  --image gcr.io/PROJECT-ID/ragapp-backend \
  --platform managed \
  --port 8000 \
  --memory 2Gi
```

#### Azure Deployment

**1. App Service:**
```bash
# Create resource group
az group create --name RagAppRG --location "East US"

# Create App Service plan
az appservice plan create \
  --name RagAppPlan \
  --resource-group RagAppRG \
  --sku B2 \
  --is-linux

# Create web app
az webapp create \
  --resource-group RagAppRG \
  --plan RagAppPlan \
  --name ragapp-backend \
  --runtime "PYTHON|3.9"
```

---

## Environment Configuration

### Production Environment Variables

**Backend** (`.env` file):
```bash
# Application settings
ENVIRONMENT=production
DEBUG=False
API_HOST=0.0.0.0
API_PORT=8000

# Security
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# Database (if using external storage)
DATABASE_URL=postgresql://user:pass@host:5432/ragapp

# Model settings
EMBED_MODEL_NAME=Omartificial-Intelligence-Space/Arabic-Triplet-Matryoshka-V2
MODEL_CACHE_DIR=/app/models

# Storage
KB_STORAGE_PATH=/app/kb
MAX_UPLOAD_SIZE=100MB

# Logging
LOG_LEVEL=INFO
LOG_FILE=/app/logs/ragapp.log
```

### Performance Tuning

**1. Gunicorn Configuration** (`gunicorn.conf.py`):
```python
bind = "0.0.0.0:8000"
workers = 2  # Adjust based on CPU cores
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 300  # For large file uploads
keepalive = 5
```

**2. Nginx Optimizations:**
```nginx
# Add to server block
gzip on;
gzip_types text/plain text/css application/json application/javascript;

# Cache static files
location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}

# Rate limiting
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
location /api/ {
    limit_req zone=api burst=20 nodelay;
    # ... rest of proxy config
}
```

---

## Security Considerations

### 1. HTTPS/SSL Setup

**Let's Encrypt (Free SSL):**
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 2. Firewall Configuration

```bash
# UFW (Ubuntu)
sudo ufw allow ssh
sudo ufw allow 'Nginx Full'
sudo ufw enable

# iptables
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
```

### 3. Application Security

**Rate limiting in FastAPI:**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/query")
@limiter.limit("10/minute")
async def query(request: Request, q: Q):
    # ... existing code
```

### 4. File Upload Security

```python
# File type validation
ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

def validate_file(file: UploadFile):
    # Check extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, f"File type {ext} not allowed")
    
    # Check size (basic check)
    if file.size > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")
```

---

## Monitoring and Logging

### 1. Application Logging

```python
import logging
from logging.handlers import RotatingFileHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('logs/ragapp.log', maxBytes=10485760, backupCount=5),
        logging.StreamHandler()
    ]
)
```

### 2. Health Checks

```python
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "docs": len(store),
        "index_size": index.ntotal if index else 0,
        "memory_usage": psutil.virtual_memory().percent
    }
```

### 3. Performance Monitoring

Consider integrating:
- **Prometheus + Grafana**: For metrics and dashboards
- **ELK Stack**: For log aggregation and analysis
- **New Relic/DataDog**: For APM monitoring

---

## Backup Strategy

### 1. Knowledge Base Backup

```bash
#!/bin/bash
# Backup script (backup.sh)
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/ragapp_$DATE"

mkdir -p $BACKUP_DIR

# Backup knowledge base
cp -r /home/ragapp/RAG-App/server/kb $BACKUP_DIR/
cp -r /home/ragapp/RAG-App/server/*.jsonl $BACKUP_DIR/
cp -r /home/ragapp/RAG-App/server/*.index $BACKUP_DIR/

# Compress
tar -czf $BACKUP_DIR.tar.gz $BACKUP_DIR
rm -rf $BACKUP_DIR

# Keep only last 7 days
find /backups -name "ragapp_*.tar.gz" -mtime +7 -delete
```

### 2. Automated Backups

```bash
# Add to crontab
0 2 * * * /home/ragapp/backup.sh
```

---

## Troubleshooting Production Issues

### Common Production Problems

1. **High Memory Usage:**
   - Monitor embedding model memory usage
   - Consider model quantization
   - Implement batch processing for large uploads

2. **Slow Query Response:**
   - Optimize FAISS index parameters
   - Implement result caching
   - Use connection pooling

3. **File Upload Timeouts:**
   - Increase nginx timeout settings
   - Implement chunked upload
   - Add progress indicators

### Log Analysis

```bash
# Monitor application logs
tail -f /home/ragapp/RAG-App/server/logs/ragapp.log

# Monitor nginx logs
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log

# Monitor system resources
htop
iostat -x 1
```
