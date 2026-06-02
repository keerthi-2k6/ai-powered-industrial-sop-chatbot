# 🚀 Deployment Guide for AI-Powered Industrial Chatbot

This guide provides comprehensive instructions for deploying the SOP Chatbot in various environments, from local development to production.

## 📋 Table of Contents

1. [Local Development Setup](#local-development-setup)
2. [Production Deployment](#production-deployment)
3. [Docker Deployment](#docker-deployment)
4. [Cloud Deployment](#cloud-deployment)
5. [Performance Optimization](#performance-optimization)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)
7. [Security Considerations](#security-considerations)

## 🏠 Local Development Setup

### Prerequisites
- Python 3.8+
- 4GB+ RAM
- 2GB+ free disk space
- Modern web browser

### Step-by-Step Setup

1. **Clone and Setup Environment**
   ```bash
   git clone <repository-url>
   cd sop-chatbot
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate Sample Data**
   ```bash
   python generate_sop.py
   ```

4. **Build Vector Index**
   ```bash
   python ingest.py --docs sop_docs
   ```

5. **Start Development Server**
   ```bash
   python main.py
   ```

6. **Access Application**
   - Open browser to `http://localhost:8000`
   - Test all functionality

## 🏭 Production Deployment

### Option 1: Traditional Server Deployment

#### Requirements
- Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- Python 3.8+
- Nginx (recommended)
- 8GB+ RAM
- 10GB+ storage

#### Installation Steps

1. **System Setup**
   ```bash
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install Python and dependencies
   sudo apt install python3.9 python3.9-venv python3.9-dev build-essential -y
   sudo apt install nginx -y
   ```

2. **Application Setup**
   ```bash
   # Create application user
   sudo useradd -m -s /bin/bash sopchatbot
   sudo su - sopchatbot
   
   # Clone and setup application
   git clone <repository-url> /home/sopchatbot/sop-chatbot
   cd /home/sopchatbot/sop-chatbot
   python3.9 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Gunicorn**
   ```bash
   # Install Gunicorn
   pip install gunicorn
   
   # Create Gunicorn configuration
   cat > gunicorn.conf.py << EOF
   bind = "127.0.0.1:8000"
   workers = 4
   worker_class = "uvicorn.workers.UvicornWorker"
   worker_connections = 1000
   max_requests = 1000
   max_requests_jitter = 100
   timeout = 30
   keepalive = 2
   preload_app = True
   EOF
   ```

4. **Create Systemd Service**
   ```bash
   sudo tee /etc/systemd/system/sop-chatbot.service > /dev/null << EOF
   [Unit]
   Description=SOP Chatbot Application
   After=network.target
   
   [Service]
   Type=exec
   User=sopchatbot
   Group=sopchatbot
   WorkingDirectory=/home/sopchatbot/sop-chatbot
   Environment=PATH=/home/sopchatbot/sop-chatbot/venv/bin
   ExecStart=/home/sopchatbot/sop-chatbot/venv/bin/gunicorn -c gunicorn.conf.py main:app
   ExecReload=/bin/kill -s HUP \$MAINPID
   Restart=always
   RestartSec=3
   
   [Install]
   WantedBy=multi-user.target
   EOF
   
   sudo systemctl daemon-reload
   sudo systemctl enable sop-chatbot
   sudo systemctl start sop-chatbot
   ```

5. **Configure Nginx**
   ```bash
   sudo tee /etc/nginx/sites-available/sop-chatbot > /dev/null << EOF
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host \$host;
           proxy_set_header X-Real-IP \$remote_addr;
           proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto \$scheme;
           
           # WebSocket support
           proxy_http_version 1.1;
           proxy_set_header Upgrade \$http_upgrade;
           proxy_set_header Connection "upgrade";
           
           # Timeouts
           proxy_connect_timeout 60s;
           proxy_send_timeout 60s;
           proxy_read_timeout 60s;
       }
       
       # Static files
       location /static/ {
           alias /home/sopchatbot/sop-chatbot/static/;
           expires 1y;
           add_header Cache-Control "public, immutable";
       }
   }
   EOF
   
   sudo ln -s /etc/nginx/sites-available/sop-chatbot /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

6. **SSL Configuration (Optional)**
   ```bash
   # Install Certbot
   sudo apt install certbot python3-certbot-nginx -y
   
   # Get SSL certificate
   sudo certbot --nginx -d your-domain.com
   ```

### Option 2: Docker Deployment

#### Dockerfile
```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start application
CMD ["python", "main.py"]
```

#### Docker Compose
```yaml
version: '3.8'

services:
  sop-chatbot:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./sop_docs:/app/sop_docs
      - ./index_data:/app/index_data
      - ./logs:/app/logs
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - sop-chatbot
    restart: unless-stopped
```

#### Deployment Commands
```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Scale application
docker-compose up -d --scale sop-chatbot=3

# Update application
docker-compose pull
docker-compose up -d
```

## ☁️ Cloud Deployment

### AWS Deployment

#### Using EC2
1. **Launch EC2 Instance**
   - Instance type: t3.medium or larger
   - AMI: Ubuntu 20.04 LTS
   - Security groups: Allow HTTP/HTTPS and SSH

2. **Install Docker**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo usermod -aG docker ubuntu
   ```

3. **Deploy Application**
   ```bash
   git clone <repository-url>
   cd sop-chatbot
   docker-compose up -d
   ```

#### Using ECS (Elastic Container Service)
1. **Create ECS Cluster**
2. **Create Task Definition**
3. **Create Service**
4. **Configure Load Balancer**

### Google Cloud Platform

#### Using Cloud Run
```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT-ID/sop-chatbot

# Deploy to Cloud Run
gcloud run deploy sop-chatbot \
  --image gcr.io/PROJECT-ID/sop-chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Azure Deployment

#### Using Container Instances
```bash
# Build and push to Azure Container Registry
az acr build --registry myregistry --image sop-chatbot .

# Deploy to Container Instances
az container create \
  --resource-group myResourceGroup \
  --name sop-chatbot \
  --image myregistry.azurecr.io/sop-chatbot:latest \
  --ports 8000 \
  --cpu 2 \
  --memory 4
```

## ⚡ Performance Optimization

### Backend Optimization

1. **Model Optimization**
   ```python
   # Use smaller, faster model for production
   model_name = 'all-MiniLM-L6-v2'  # Fast and efficient
   
   # Or use quantized model
   model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
   ```

2. **Caching**
   ```python
   from functools import lru_cache
   
   @lru_cache(maxsize=1000)
   def cached_query(query: str):
       return vector_store.query(query)
   ```

3. **Async Processing**
   ```python
   import asyncio
   from concurrent.futures import ThreadPoolExecutor
   
   executor = ThreadPoolExecutor(max_workers=4)
   
   async def async_query(query: str):
       loop = asyncio.get_event_loop()
       return await loop.run_in_executor(executor, vector_store.query, query)
   ```

### Database Optimization

1. **FAISS Index Optimization**
   ```python
   # For large datasets, use IVF index
   quantizer = faiss.IndexFlatL2(dim)
   index = faiss.IndexIVFFlat(quantizer, dim, nlist=100)
   index.train(embeddings)
   index.add(embeddings)
   ```

2. **Memory Management**
   ```python
   # Use memory mapping for large indices
   index = faiss.read_index("index.faiss", faiss.IO_FLAG_MMAP)
   ```

### Frontend Optimization

1. **Static File Caching**
   ```nginx
   location /static/ {
       alias /app/static/;
       expires 1y;
       add_header Cache-Control "public, immutable";
   }
   ```

2. **Gzip Compression**
   ```nginx
   gzip on;
   gzip_types text/plain text/css application/json application/javascript;
   gzip_min_length 1000;
   ```

## 📊 Monitoring and Maintenance

### Health Monitoring

1. **Application Health Checks**
   ```bash
   # Check application status
   curl http://localhost:8000/health
   
   # Monitor logs
   tail -f /var/log/sop-chatbot.log
   ```

2. **System Monitoring**
   ```bash
   # Install monitoring tools
   sudo apt install htop iotop nethogs
   
   # Monitor resources
   htop
   iotop
   ```

### Log Management

1. **Configure Logging**
   ```python
   import logging
   from logging.handlers import RotatingFileHandler
   
   # Setup rotating file handler
   handler = RotatingFileHandler(
       'logs/sop-chatbot.log',
       maxBytes=10*1024*1024,  # 10MB
       backupCount=5
   )
   logging.basicConfig(
       level=logging.INFO,
       handlers=[handler]
   )
   ```

2. **Log Rotation**
   ```bash
   # Configure logrotate
   sudo tee /etc/logrotate.d/sop-chatbot > /dev/null << EOF
   /home/sopchatbot/sop-chatbot/logs/*.log {
       daily
       missingok
       rotate 7
       compress
       delaycompress
       notifempty
       create 644 sopchatbot sopchatbot
   }
   EOF
   ```

### Backup Strategy

1. **Application Backup**
   ```bash
   # Create backup script
   cat > backup.sh << EOF
   #!/bin/bash
   BACKUP_DIR="/backups/sop-chatbot"
   APP_DIR="/home/sopchatbot/sop-chatbot"
   
   mkdir -p \$BACKUP_DIR
   tar -czf \$BACKUP_DIR/sop-chatbot-\$(date +%Y%m%d).tar.gz \
       -C \$APP_DIR \
       --exclude=venv \
       --exclude=__pycache__ \
       .
   EOF
   
   chmod +x backup.sh
   
   # Schedule daily backups
   echo "0 2 * * * /home/sopchatbot/backup.sh" | crontab -
   ```

2. **Database Backup**
   ```bash
   # Backup vector index
   cp -r /home/sopchatbot/sop-chatbot/index_data /backups/
   ```

## 🔒 Security Considerations

### Application Security

1. **Input Validation**
   ```python
   from pydantic import BaseModel, validator
   
   class ChatRequest(BaseModel):
       message: str
       
       @validator('message')
       def validate_message(cls, v):
           if len(v) > 1000:
               raise ValueError('Message too long')
           return v.strip()
   ```

2. **Rate Limiting**
   ```python
   from slowapi import Limiter, _rate_limit_exceeded_handler
   from slowapi.util import get_remote_address
   from slowapi.errors import RateLimitExceeded
   
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
   
   @app.post("/chat")
   @limiter.limit("10/minute")
   def chat(request: Request, req: ChatRequest):
       # Chat logic here
   ```

### Infrastructure Security

1. **Firewall Configuration**
   ```bash
   # Configure UFW
   sudo ufw default deny incoming
   sudo ufw default allow outgoing
   sudo ufw allow ssh
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw enable
   ```

2. **SSL/TLS Configuration**
   ```nginx
   server {
       listen 443 ssl http2;
       ssl_certificate /path/to/cert.pem;
       ssl_certificate_key /path/to/key.pem;
       ssl_protocols TLSv1.2 TLSv1.3;
       ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
       ssl_prefer_server_ciphers off;
   }
   ```

### Data Security

1. **File Permissions**
   ```bash
   # Set proper permissions
   chmod 755 /home/sopchatbot/sop-chatbot
   chmod 644 /home/sopchatbot/sop-chatbot/*.py
   chmod 600 /home/sopchatbot/sop-chatbot/.env
   ```

2. **Environment Variables**
   ```bash
   # Use environment variables for sensitive data
   export SECRET_KEY="your-secret-key"
   export DATABASE_URL="your-database-url"
   ```

## 🚀 Quick Deployment Commands

### Local Development
```bash
# Quick start
git clone <repo> && cd sop-chatbot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python generate_sop.py
python ingest.py --docs sop_docs
python main.py
```

### Production with Docker
```bash
# Production deployment
git clone <repo> && cd sop-chatbot
docker-compose up -d
```

### Cloud Deployment
```bash
# AWS/GCP/Azure
git clone <repo> && cd sop-chatbot
docker build -t sop-chatbot .
docker run -p 8000:8000 sop-chatbot
```

---

**🎉 Your AI-Powered Industrial Chatbot is now ready for production deployment!**

For additional support, refer to the main README.md or create an issue in the repository.


