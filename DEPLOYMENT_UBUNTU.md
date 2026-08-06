# 🚀 Ubuntu Linux Production Deployment Guide

Complete step-by-step guide for deploying the AI Chatbot on Ubuntu Linux with Docker, Nginx reverse proxy, HTTPS support, and production-ready configurations.

---

## 📋 Prerequisites

- **Ubuntu 20.04 LTS or later** (22.04 LTS recommended)
- **2+ GB RAM**, **2+ CPU cores**, **20+ GB disk space**
- **Root or sudo access** for system installations
- **Domain name** (for HTTPS/SSL)
- **Google Gemini API key** (from Google AI Studio)

---

## 🔧 Part 1: Server Preparation (Initial Setup)

### Step 1.1: Update System Packages

```bash
sudo apt update && sudo apt upgrade -y
```

**Explanation:**
- `apt update` — Refreshes the package index from Ubuntu repositories
- `apt upgrade -y` — Upgrades all installed packages to latest versions
- `sudo` — Executes with administrative privileges
- `-y` — Automatically answers "yes" to prompts

---

### Step 1.2: Install Docker

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

**Explanation:**
- `curl` — Downloads the official Docker installation script
- `-fsSL` — Quiet download with error reporting
- Official Docker script automatically installs Docker Engine and containerd

---

### Step 1.3: Install Docker Compose (V2)

```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.3/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
docker-compose --version
```

**Explanation:**
- Downloads Docker Compose binary matching your OS and architecture (Linux/ARM64)
- `chmod +x` — Makes the binary executable
- Final command verifies successful installation

---

### Step 1.4: Add Current User to Docker Group (Optional, for Non-Root Access)

```bash
sudo usermod -aG docker $USER
newgrp docker
```

**Explanation:**
- `usermod -aG` — Adds user to docker group (membership required to run Docker commands)
- `newgrp docker` — Applies group changes to current session
- Allows running Docker without `sudo` (security trade-off; optional for production)

---

### Step 1.5: Install Additional Dependencies

```bash
sudo apt install -y curl wget git nano htop
```

**Explanation:**
- `curl, wget` — Network utilities for downloading files
- `git` — Version control (for pulling project code)
- `nano` — Text editor for editing configuration files
- `htop` — System monitoring tool (optional but useful)

---

### Step 1.6: Configure Firewall (UFW)

```bash
sudo ufw enable
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw status
```

**Explanation:**
- `ufw enable` — Activates Ubuntu Firewall
- `default deny incoming` — Blocks all inbound traffic by default
- `default allow outgoing` — Allows all outbound traffic
- Allows SSH (port 22), HTTP (port 80), and HTTPS (port 443)
- `ufw status` — Displays active firewall rules

---

## 📂 Part 2: Project Deployment

### Step 2.1: Clone/Upload Project

**Option A: Clone from Git**
```bash
cd /opt
sudo git clone <your-repo-url> chatbot-app
sudo chown -R $USER:$USER chatbot-app
cd chatbot-app
```

**Option B: Upload via SCP/SFTP**
```bash
scp -r ./project-folder user@server-ip:/opt/chatbot-app
```

**Explanation:**
- `/opt` — Standard directory for third-party applications
- `chown` — Changes ownership to your user (allows editing without sudo)

---

### Step 2.2: Create Environment File

```bash
cd /opt/chatbot-app
cp .env.example .env
nano .env
```

**Edit `.env` with your configuration:**

```env
# Application Environment
ENVIRONMENT=production
PROJECT_NAME=AI-Chatbot-VA
VERSION=1.0.0
LOG_LEVEL=info

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# Database
DATABASE_URL=sqlite:///./chatbot.db

# Google Gemini API Key (Get from: https://ai.google.dev/)
GEMINI_API_KEY=your-gemini-api-key-here

# CORS Configuration (update for your domain)
CORS_ORIGINS=["http://localhost", "http://your-domain.com", "https://your-domain.com"]

# Nginx/Frontend Configuration
FRONTEND_URL=http://your-domain.com
BACKEND_API_URL=http://your-domain.com/api

# Prometheus Metrics
ENABLE_METRICS=true
METRICS_PORT=8000

# TLS/SSL (for production HTTPS)
CERT_FILE=/etc/letsencrypt/live/your-domain.com/fullchain.pem
KEY_FILE=/etc/letsencrypt/live/your-domain.com/privkey.pem
```

**Explanation of Key Variables:**
- `ENVIRONMENT=production` — Disables debug mode
- `GEMINI_API_KEY` — Required for AI model access; get from https://ai.google.dev/
- `CORS_ORIGINS` — Restricts API access to your domain (security)
- `ENABLE_METRICS=true` — Activates Prometheus metrics for monitoring
- `CERT_FILE/KEY_FILE` — Paths for SSL certificates (set up in Part 4)

---

### Step 2.3: Verify Environment Setup

```bash
cat .env | grep -E "^[^#]" | head -15
```

**Explanation:**
- Displays first 15 non-comment lines of `.env` file
- Verify that sensitive keys are NOT displayed (they should be masked in production logs)

---

## 🐳 Part 3: Docker Compose Deployment

### Step 3.1: Create Production docker-compose.yml

See the provided [docker-compose-production.yml](./docker-compose-production.yml) file in this guide.

---

### Step 3.2: Verify Docker Images Build Successfully

```bash
docker-compose build --no-cache
```

**Explanation:**
- `--no-cache` — Rebuilds all layers from scratch (ensures fresh, up-to-date images)
- Downloads base images, installs dependencies, and builds application containers
- Check for error messages indicating missing files or dependency issues

---

### Step 3.3: Start Services in Background

```bash
docker-compose up -d
```

**Explanation:**
- `docker-compose up` — Starts all services defined in `docker-compose.yml`
- `-d` — Detached mode (runs in background; terminal remains available)
- Creates and starts: backend, frontend, nginx, prometheus, grafana containers
- Network `chatbot_net` is created automatically for inter-service communication

---

### Step 3.4: Verify Services are Running

```bash
docker-compose ps
```

**Expected output:** All services show "Up" status

```bash
docker-compose logs backend -f
```

**Explanation:**
- `docker-compose ps` — Lists all running containers with status
- `docker-compose logs` — Streams container logs
- `-f` — Follows log output in real-time (Ctrl+C to stop)
- Check for errors like API key issues, port conflicts, or database connection failures

---

### Step 3.5: Test Application Access

```bash
# Test Frontend (Nginx proxy)
curl -I http://localhost

# Test Backend API
curl http://localhost/api/health

# Test Prometheus Metrics
curl http://localhost/metrics | head -20
```

**Explanation:**
- `curl -I` — Fetches HTTP headers only (checks if service responds)
- Health endpoint should return `{"status": "ok"}`
- Metrics endpoint should show Prometheus format output
- Any errors indicate networking or service misconfiguration

---

## 🔐 Part 4: Nginx Configuration with HTTPS

### Step 4.1: Install Certbot for SSL/TLS Certificates

```bash
sudo apt install -y certbot python3-certbot-nginx
```

**Explanation:**
- `certbot` — Tool for obtaining free SSL/TLS certificates from Let's Encrypt
- `python3-certbot-nginx` — Plugin that automates Nginx configuration for HTTPS

---

### Step 4.2: Obtain SSL Certificate

```bash
sudo certbot certonly --standalone \
  -d your-domain.com \
  -d www.your-domain.com \
  --email admin@your-domain.com \
  --agree-tos \
  --non-interactive
```

**Explanation:**
- `--standalone` — Temporarily stops services to validate domain ownership
- `-d` — Specifies domain names to include in certificate (repeat for multiple)
- `--email` — Your contact email for certificate notifications
- `--agree-tos` — Automatically agrees to Let's Encrypt Terms of Service
- `--non-interactive` — Bypasses user prompts
- Certificates stored in `/etc/letsencrypt/live/your-domain.com/`

**Command Breakdown:**
1. Validating domain ownership by temporarily binding to port 80
2. Downloading certificate files from Let's Encrypt
3. Storing certificates: `fullchain.pem` (certificate + chain), `privkey.pem` (private key)

---

### Step 4.3: Set Up Certificate Auto-Renewal

```bash
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
sudo systemctl status certbot.timer
```

**Explanation:**
- `certbot.timer` — Systemd timer that automatically renews certificates 30 days before expiration
- `enable` — Ensures renewal runs on every system boot
- `start` — Activates the timer immediately
- `status` — Shows timer status and next scheduled run

---

### Step 4.4: Configure HTTPS-Ready Nginx

Stop the current Nginx container and update configuration:

```bash
docker-compose stop nginx
```

Update the `nginx/default.conf` file (see Part 5 for HTTPS configuration).

---

## 📝 Part 5: Production Nginx Configuration

### Step 5.1: Create HTTPS-Ready Nginx Config

Replace contents of `nginx/default.conf` with:

```nginx
# =============================================================================
# Production HTTPS-Ready Nginx Configuration
# Reverse proxy with SSL/TLS support, compression, and security headers
# =============================================================================

# Redirect HTTP to HTTPS (remove this if using staging/non-HTTPS environment)
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    return 301 https://$server_name$request_uri;
}

# Main HTTPS Server Block
server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;

    # ==========================================================================
    # SSL/TLS Certificate Configuration
    # Paths must match Let's Encrypt certificate locations from Step 4.2
    # ==========================================================================
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # HSTS: Forces browser to use HTTPS for future requests (1 year)
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Client Request Body Size Limit (for file uploads)
    client_max_body_size 10M;

    # ========================================================================
    # Security Headers
    # ========================================================================
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;

    # ========================================================================
    # Gzip Compression (reduces response size)
    # ========================================================================
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript 
               application/x-javascript application/xml+rss 
               application/json application/javascript;

    # ========================================================================
    # Route 1: Frontend (React SPA)
    # All requests to / go to frontend Nginx service on port 80
    # ========================================================================
    location / {
        proxy_pass http://frontend:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-Host $server_name;

        # Cache busting for static assets
        expires 1h;
        add_header Cache-Control "public, max-age=3600";
    }

    # ========================================================================
    # Route 2: Backend REST API
    # All requests to /api/* are proxied to backend FastAPI (port 8000)
    # ========================================================================
    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_http_version 1.1;
        
        # WebSocket upgrade headers (for future real-time features)
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        
        # Standard proxy headers
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Extended timeouts for AI response processing (Gemini API calls)
        proxy_connect_timeout 60s;
        proxy_send_timeout 120s;
        proxy_read_timeout 120s;
        
        # Buffering settings (important for large AI responses)
        proxy_buffering on;
        proxy_buffer_size 4k;
        proxy_buffers 24 4k;
        proxy_busy_buffers_size 8k;
    }

    # ========================================================================
    # Route 3: Prometheus Metrics (restricted endpoint)
    # ========================================================================
    location /metrics {
        proxy_pass http://backend:8000/metrics;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;

        # Optional: Restrict metrics access to localhost only
        # allow 127.0.0.1;
        # allow 172.0.0.0/8;  # Docker internal network
        # deny all;
    }

    # ========================================================================
    # Route 4: Custom Error Pages
    # ========================================================================
    error_page 500 502 503 504 /50x.html;
    location = /50x.html {
        root /usr/share/nginx/html;
    }

    # ========================================================================
    # Logging
    # ========================================================================
    access_log /var/log/nginx/access.log combined;
    error_log /var/log/nginx/error.log warn;
}
```

---

## 🔄 Part 6: Service Management & Auto-Restart

### Step 6.1: Create Systemd Service File

```bash
sudo nano /etc/systemd/system/chatbot-docker.service
```

**Paste this configuration:**

```ini
[Unit]
Description=AI Chatbot Docker Compose Stack
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/chatbot-app

# Environment variables
EnvironmentFile=/opt/chatbot-app/.env

# Start Services
ExecStart=/usr/bin/docker-compose -f docker-compose-production.yml up -d

# Stop Services
ExecStop=/usr/bin/docker-compose -f docker-compose-production.yml down

# Restart on failure
OnFailure=chatbot-docker-restart.service

[Install]
WantedBy=multi-user.target
```

**Explanation:**
- `[Unit]` section: Defines service dependencies and ordering
  - `After=docker.service` — Waits for Docker to start first
  - `Requires=docker.service` — Fails if Docker service not available
- `[Service]` section: Execution behavior
  - `WorkingDirectory` — Sets `/opt/chatbot-app` as working directory (for relative paths)
  - `EnvironmentFile` — Loads `.env` file for container environment variables
  - `ExecStart` — Command to start all containers
  - `ExecStop` — Graceful shutdown command
- `[Install]` section: Installation configuration
  - `WantedBy=multi-user.target` — Service auto-starts on boot in multi-user mode

---

### Step 6.2: Enable Auto-Start on Boot

```bash
sudo systemctl daemon-reload
sudo systemctl enable chatbot-docker.service
sudo systemctl start chatbot-docker.service
sudo systemctl status chatbot-docker.service
```

**Explanation:**
- `daemon-reload` — Reloads systemd configuration files after edit
- `enable` — Marks service for auto-start on system boot
- `start` — Immediately starts the service
- `status` — Shows current service status and recent logs

---

### Step 6.3: Verify Services Started Successfully

```bash
sleep 10  # Wait for services to fully start
docker-compose ps
curl https://your-domain.com/api/health
```

**Explanation:**
- `sleep 10` — Waits 10 seconds (containers need time to initialize)
- First curl command shows container status
- Second curl command tests that frontend, reverse proxy, and backend are all working

---

## 📊 Part 7: Monitoring & Log Management

### Step 7.1: View Container Logs

```bash
# View logs from all services
docker-compose logs -f

# View logs from specific service
docker-compose logs -f backend

# View last 100 lines of nginx logs
docker-compose logs --tail=100 nginx

# View logs with timestamps
docker-compose logs -f -t
```

**Explanation:**
- `-f` — Follows (streams) new log entries in real-time
- `--tail=N` — Shows last N lines of logs (useful for large log files)
- `-t` — Includes timestamps for each log entry
- Service-specific logs help isolate issues to particular components

---

### Step 6.2: Access Grafana Monitoring Dashboard

```bash
# Get Grafana admin password
docker-compose exec grafana cat /etc/grafana/provisioning/datasources/datasource.yml
```

**Access Grafana:**
1. Open browser: `https://your-domain.com:3000` (or `http://localhost:3000` if local)
2. Default login: `admin` / `admin`
3. Change password immediately in Settings → User Profile
4. View pre-configured dashboard: Dashboards → "Chatbot Performance Dashboard"

**Explanation:**
- Grafana visualizes metrics collected by Prometheus
- Pre-configured to show API response times, error rates, container resource usage
- Real-time performance monitoring for early issue detection

---

## 🔧 Part 8: Maintenance & Updates

### Step 8.1: Regular Backup (Database & Logs)

```bash
# Create backup directory
mkdir -p /backups/chatbot

# Backup database (SQLite)
docker-compose exec backend cp /app/chatbot.db /app/chatbot.db.backup
docker cp $(docker-compose ps -q backend):/app/chatbot.db /backups/chatbot/chatbot_$(date +%Y%m%d_%H%M%S).db

# Backup docker volumes
docker run --rm -v chatbot-app_chatbot_data:/data -v /backups:/backup \
  alpine tar czf /backup/chatbot_volumes_$(date +%Y%m%d_%H%M%S).tar.gz -C /data .
```

**Explanation:**
- Creates timestamped backups to preserve data before updates
- SQLite database contains all chat history and sessions
- Volume backups preserve persistent data if containers are removed

---

### Step 8.2: Update Application Code

```bash
cd /opt/chatbot-app

# Pull latest code from repository
git pull origin main

# Rebuild containers with latest code
docker-compose build --no-cache

# Restart services with new images
docker-compose down
docker-compose up -d

# Verify services restarted
sleep 10
docker-compose ps
```

**Explanation:**
- `git pull` — Fetches latest changes from remote repository
- `build --no-cache` — Forces full rebuild of images (includes latest dependencies)
- `down` then `up` — Clean restart ensures all new changes are active
- Services automatically restart if configured with restart policies

---

### Step 8.3: Renew SSL Certificate (Automatic)

```bash
# Check certificate renewal schedule
sudo certbot renew --dry-run

# Force immediate renewal (if needed)
sudo certbot renew --force-renewal
```

**Explanation:**
- Certbot timer automatically renews 30 days before expiration
- `--dry-run` — Tests renewal process without making changes
- `--force-renewal` — Forces renewal even if not required (useful for testing)

---

## 🚨 Part 9: Troubleshooting

### Issue: Containers Not Starting

```bash
# Check Docker daemon status
sudo systemctl status docker

# Restart Docker service
sudo systemctl restart docker

# View detailed container errors
docker-compose logs -f

# Check port conflicts
sudo netstat -tlnp | grep -E ':(80|443|8000|3000|3001)'
```

**Explanation:**
- Docker daemon must be running for containers to start
- Logs show specific initialization errors
- Port conflicts prevent services from binding to required ports

---

### Issue: 502 Bad Gateway Error

```bash
# Check backend service status
curl -v http://localhost:8000/api/health

# Verify Nginx can reach backend
docker-compose exec nginx curl http://backend:8000/api/health

# Check backend logs for errors
docker-compose logs backend -f
```

**Explanation:**
- 502 indicates Nginx can't reach backend server
- Network connectivity issue between containers
- Backend service might be crashing on startup (check logs)

---

### Issue: High Memory/CPU Usage

```bash
# Monitor resource usage
docker stats

# Check which process is consuming resources
docker-compose exec backend ps aux

# Adjust container resource limits in docker-compose.yml
# (See [docker-compose-production.yml](./docker-compose-production.yml))
```

**Explanation:**
- `docker stats` — Real-time resource usage for each container
- Can identify memory leaks or CPU-intensive operations
- Resource limits prevent one service from crashing the entire stack

---

### Issue: SSL Certificate Errors

```bash
# Check certificate validity
sudo openssl x509 -in /etc/letsencrypt/live/your-domain.com/fullchain.pem -text -noout

# Check certificate expiration
sudo certbot certificates

# Manually restart Nginx after certificate update
docker-compose restart nginx
```

**Explanation:**
- Verifies certificate chain and expiration date
- Certificate issues prevent HTTPS connections
- Nginx needs to reload configuration after certificate updates

---

## 📋 Part 10: Production Checklist

Before going live, verify:

- [ ] Environment variables configured (`.env` with real Gemini API key)
- [ ] SSL certificate obtained and configured
- [ ] Firewall rules active (allowing ports 22, 80, 443)
- [ ] All services running: `docker-compose ps` shows all "Up"
- [ ] Frontend accessible: `curl https://your-domain.com`
- [ ] API responding: `curl https://your-domain.com/api/health`
- [ ] Monitoring working: Access Grafana at `https://your-domain.com:3000`
- [ ] Auto-restart enabled: `sudo systemctl status chatbot-docker.service`
- [ ] Certificate auto-renewal configured: `sudo systemctl status certbot.timer`
- [ ] Backups scheduled: Cron job or backup script ready
- [ ] Logs centralized: Monitoring tools collecting application logs
- [ ] DNS pointing to server: `nslookup your-domain.com` shows correct IP

---

## 📞 Support & Debugging

**Quick Commands Reference:**

```bash
# Full system status
docker-compose ps && docker-compose logs -f

# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend

# View resource usage
docker stats

# Clean up unused containers/images
docker system prune -a

# SSH into running container
docker-compose exec backend bash

# Check network connectivity between containers
docker-compose exec nginx ping backend
```

---

**Deployment Complete! 🎉**

Your AI Chatbot is now running on Ubuntu Linux with production-grade Nginx reverse proxy, HTTPS/SSL support, auto-restart policies, and comprehensive monitoring.

