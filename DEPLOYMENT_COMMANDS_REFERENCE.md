# 🚀 Ubuntu Linux Deployment - Quick Reference Guide

Cheatsheet for common commands and operations during deployment and maintenance.

---

## 📋 Pre-Deployment Checklist

```bash
# 1. Verify system resources (minimum requirements)
free -h                          # RAM: 2+ GB free
df -h /                          # Disk: 20+ GB available
nproc                            # CPU cores (should be 2+)

# 2. Verify Ubuntu version (20.04 LTS or later)
lsb_release -a

# 3. Verify Docker installation
docker --version
docker-compose --version

# 4. Verify firewall rules
sudo ufw status verbose

# 5. Verify domain resolves to server IP
nslookup your-domain.com

# 6. Verify port accessibility (from external)
curl -I https://your-domain.com
```

---

## 🔧 System Setup Commands

### Install Docker & Docker Compose

```bash
# Docker
curl -fsSL https://get.docker.com -o get-docker.sh && sudo sh get-docker.sh

# Docker Compose v2.20.3
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.3/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installations
docker --version && docker-compose --version
```

### Add User to Docker Group (Optional)

```bash
sudo usermod -aG docker $USER
newgrp docker
docker ps  # Test without sudo
```

### Configure Firewall

```bash
# Enable firewall
sudo ufw enable

# Allow SSH, HTTP, HTTPS
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow specific IP to access metrics
sudo ufw allow from 203.0.113.0 to any port 9090

# Status
sudo ufw status numbered
```

---

## 📁 Project Deployment

### Clone Project & Setup Environment

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/your-repo/chatbot-app.git
sudo chown -R $USER:$USER chatbot-app
cd chatbot-app

# Copy and edit environment file
cp .env.example .env
nano .env

# Verify configuration
cat .env | grep -v "^#" | grep -v "^$"
```

### Build & Start Services

```bash
# Build Docker images
docker-compose build --no-cache

# Start all services
docker-compose -f docker-compose-production.yml up -d

# Wait for initialization
sleep 10

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Verify Deployment

```bash
# Frontend (Nginx reverse proxy)
curl -I http://localhost

# Backend API health
curl http://localhost/api/health | jq .

# Prometheus metrics (first 20 lines)
curl http://localhost/metrics | head -20

# Check container resource usage
docker stats --no-stream
```

---

## 🔐 SSL/TLS Certificate Management

### Install Certbot

```bash
# Install certbot and Nginx plugin
sudo apt install -y certbot python3-certbot-nginx

# Verify installation
certbot --version
```

### Obtain SSL Certificate

```bash
# Obtain certificate (will prompt for email)
sudo certbot certonly --standalone \
  -d your-domain.com \
  -d www.your-domain.com \
  --email admin@your-domain.com \
  --agree-tos \
  --non-interactive

# Verify certificate installed
sudo ls -la /etc/letsencrypt/live/your-domain.com/

# Check certificate details
sudo openssl x509 -in /etc/letsencrypt/live/your-domain.com/fullchain.pem -text -noout | grep -E "(Subject|Issuer|Not Before|Not After)"

# Check certificate expiration date
sudo certbot certificates
```

### Update Nginx Configuration for HTTPS

```bash
# Backup current config
cp nginx/default.conf nginx/default.conf.backup

# Replace with HTTPS-ready config
cp nginx/default-https.conf nginx/default.conf

# Update domain in nginx config
sed -i 's/your-domain.com/YOUR_ACTUAL_DOMAIN/g' nginx/default.conf

# Restart Nginx
docker-compose restart nginx

# Test HTTPS connection
curl -I https://your-domain.com
```

### Set Up Automatic Certificate Renewal

```bash
# Enable and start certbot timer
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# Verify timer status
sudo systemctl status certbot.timer

# Test renewal (dry-run, no changes)
sudo certbot renew --dry-run

# Check renewal schedule
sudo systemctl list-timers --all | grep certbot
```

---

## 🔄 Service Management (Systemd)

### Install Systemd Service

```bash
# Copy service file to system directory
sudo cp chatbot-docker.service /etc/systemd/system/

# Reload systemd daemon
sudo systemctl daemon-reload

# Enable auto-start on boot
sudo systemctl enable chatbot-docker.service

# Start service
sudo systemctl start chatbot-docker.service

# Check status
sudo systemctl status chatbot-docker.service
```

### Service Control Commands

```bash
# Start service
sudo systemctl start chatbot-docker.service

# Stop service
sudo systemctl stop chatbot-docker.service

# Restart service
sudo systemctl restart chatbot-docker.service

# Check if running
sudo systemctl is-active chatbot-docker.service

# Check if enabled (auto-start)
sudo systemctl is-enabled chatbot-docker.service

# View service logs
sudo journalctl -u chatbot-docker.service -f

# View last 100 log lines
sudo journalctl -u chatbot-docker.service -n 100 --no-pager

# View logs since last boot
sudo journalctl -u chatbot-docker.service -b

# View service configuration
sudo systemctl cat chatbot-docker.service

# Edit service file
sudo systemctl edit --full chatbot-docker.service

# Reload systemd (after editing service file)
sudo systemctl daemon-reload

# Disable auto-start
sudo systemctl disable chatbot-docker.service
```

---

## 📊 Monitoring & Logs

### Docker Container Status

```bash
# List all containers with status
docker-compose ps

# Watch containers in real-time
watch -n 5 'docker-compose ps'

# Check container resource usage
docker stats

# Get container IP address
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' chatbot-backend

# Check container environment variables
docker-compose exec backend env | grep -i gemini
```

### Container Logs

```bash
# Follow all service logs
docker-compose logs -f

# Follow specific service logs
docker-compose logs -f backend
docker-compose logs -f nginx
docker-compose logs -f prometheus

# View last N lines
docker-compose logs --tail=50 backend

# View logs with timestamps
docker-compose logs -f -t

# Filter logs by timestamp
docker-compose logs backend --since 2024-01-15T00:00:00

# Save logs to file
docker-compose logs backend > backend-logs.txt
```

### System Logs

```bash
# View service startup logs
sudo journalctl -u chatbot-docker.service --no-pager

# Follow service logs in real-time
sudo journalctl -u chatbot-docker.service -f

# View Docker daemon logs
sudo journalctl -u docker.service -f

# View all errors in last hour
sudo journalctl --since "1 hour ago" --priority err
```

### Monitoring Dashboards

```bash
# Access Grafana
# URL: https://your-domain.com:3000 (if exposed through Nginx)
# or http://your-domain.com/grafana/
# Default login: admin / admin (CHANGE IN PRODUCTION!)

# Check Prometheus status
curl http://localhost:9090/-/healthy

# View Prometheus targets
curl http://localhost:9090/api/v1/targets | jq .

# Query metrics from Prometheus
curl 'http://localhost:9090/api/v1/query?query=up'
```

---

## 🔄 Updates & Maintenance

### Update Application Code

```bash
# Pull latest code from repository
cd /opt/chatbot-app
git pull origin main

# Rebuild Docker images (includes latest dependencies)
docker-compose build --no-cache

# Stop old services gracefully
docker-compose down

# Start with new images
docker-compose -f docker-compose-production.yml up -d

# Wait for startup
sleep 10

# Verify all services running
docker-compose ps

# Check logs for errors
docker-compose logs backend
```

### Backup Database & Volumes

```bash
# Create backup directory
mkdir -p /backups/chatbot/$(date +%Y%m%d)

# Backup SQLite database (while running)
docker-compose exec backend cp /app/data/chatbot.db /tmp/chatbot.db
docker cp $(docker-compose ps -q backend):/tmp/chatbot.db /backups/chatbot/$(date +%Y%m%d)/

# Backup all volumes
docker run --rm \
  -v chatbot-app_chatbot_data:/data \
  -v /backups:/backup \
  alpine tar czf /backup/chatbot_volumes_$(date +%Y%m%d_%H%M%S).tar.gz -C /data .

# List backups
ls -lh /backups/chatbot/
```

### Restore from Backup

```bash
# Stop services
docker-compose down

# Restore database
docker run --rm \
  -v chatbot-app_chatbot_data:/data \
  -v /backups:/backup \
  alpine tar xzf /backup/chatbot_volumes_YYYYMMDD_HHMMSS.tar.gz -C /data

# Start services
docker-compose -f docker-compose-production.yml up -d
```

### Clean Up Unused Docker Resources

```bash
# Remove stopped containers
docker container prune -f

# Remove dangling images
docker image prune -f

# Remove unused volumes
docker volume prune -f

# Full cleanup (remove all unused: containers, images, networks, volumes)
# WARNING: removes everything not actively in use
docker system prune -a --volumes -f

# Show disk usage
docker system df
```

---

## 🚨 Troubleshooting

### Diagnose Startup Issues

```bash
# Check Docker daemon status
sudo systemctl status docker

# Restart Docker service
sudo systemctl restart docker

# Check systemd service status
sudo systemctl status chatbot-docker.service

# View detailed service logs
sudo journalctl -u chatbot-docker.service -n 50 --no-pager

# Check port availability (should show Nginx listening)
sudo netstat -tlnp | grep -E ':(80|443|8000|3000|9090)'

# Check network connectivity between containers
docker-compose exec nginx ping backend
docker-compose exec backend curl http://backend:8000/health
```

### Fix 502 Bad Gateway

```bash
# Check backend is running and responding
docker-compose ps backend
curl http://localhost:8000/api/health

# Check backend logs for errors
docker-compose logs -f backend --tail=50

# Check Nginx can reach backend
docker-compose exec nginx curl http://backend:8000/api/health

# Restart backend
docker-compose restart backend

# Restart Nginx
docker-compose restart nginx

# Check Nginx configuration syntax
docker-compose exec nginx nginx -t
```

### Fix Certificate/SSL Errors

```bash
# Check certificate exists
sudo ls -la /etc/letsencrypt/live/your-domain.com/

# Check certificate validity
sudo openssl x509 -in /etc/letsencrypt/live/your-domain.com/fullchain.pem -noout -dates

# Check certificate chain
sudo openssl verify -CAfile /etc/letsencrypt/live/your-domain.com/chain.pem /etc/letsencrypt/live/your-domain.com/fullchain.pem

# Force certificate renewal
sudo certbot renew --force-renewal

# Restart Nginx after certificate update
docker-compose restart nginx

# Test SSL connection
openssl s_client -connect your-domain.com:443
```

### High Memory/CPU Usage

```bash
# Check resource usage per container
docker stats --no-stream

# Check process inside container consuming resources
docker-compose exec backend ps aux --sort=-%mem

# Check database size
docker-compose exec backend du -h /app/data/

# Check disk space on host
df -h /

# Check inode usage (can fill up from too many small files)
df -i /
```

### Container Crashes on Startup

```bash
# Check container exit code
docker-compose up backend

# View detailed error logs
docker-compose logs backend

# Test container with interactive shell
docker-compose exec backend bash

# Check environment variables are correct
docker-compose exec backend env | grep -E "GEMINI|DATABASE"

# Run container with debug logging
ENVIRONMENT=development docker-compose up backend
```

---

## 🔍 Performance Tuning

### Optimize Backend Performance

```bash
# Monitor API response times
docker-compose exec prometheus curl 'http://localhost:9090/api/v1/query?query=http_request_duration_seconds_bucket'

# Check database query performance
docker-compose exec backend sqlite3 chatbot.db ".timer on" "SELECT * FROM chat_messages LIMIT 10;"

# Increase worker count (if CPU utilization < 80%)
docker-compose.yml: API_WORKERS=8
docker-compose restart backend
```

### Optimize Nginx Performance

```bash
# Check Nginx cache hit rate
docker-compose logs nginx | grep "cache" | head -20

# Monitor proxy buffer usage
docker-compose exec nginx cat /var/log/nginx/access.log | tail -100
```

### Monitor Prometheus Storage

```bash
# Check metric storage size
du -sh /var/lib/docker/volumes/chatbot-app_prometheus_data/_data/

# Query metric cardinality (number of unique metric series)
curl 'http://localhost:9090/api/v1/label/__name__/values' | jq 'length'
```

---

## 🆘 Emergency Recovery

### Force Stop All Containers

```bash
# Immediate stop (SIGKILL, no graceful shutdown)
docker-compose kill

# Reset to clean state (removes containers/networks, keeps volumes)
docker-compose down
```

### Restore From Emergency Backup

```bash
# Stop everything
docker-compose kill

# Remove volumes to reset state
docker volume rm chatbot-app_chatbot_data

# Restore backup
docker run --rm \
  -v chatbot-app_chatbot_data:/data \
  -v /backups:/backup \
  alpine tar xzf /backup/chatbot_volumes_LATEST.tar.gz -C /data

# Start fresh
docker-compose -f docker-compose-production.yml up -d
```

### Rollback to Previous Version

```bash
# View image history
docker images | grep chatbot

# Stop current version
docker-compose down

# Use specific image tag
docker-compose -f docker-compose.yml up -d  # Will use previous image if not rebuilt

# Or rebuild from Git
git checkout previous-commit-hash
docker-compose build --no-cache
docker-compose up -d
```

---

## 📞 Support Commands

### Collect Diagnostic Information

```bash
# Create diagnostic report
cat > /tmp/diagnostic_report.txt << EOF
=== System Information ===
$(uname -a)

=== Ubuntu Version ===
$(lsb_release -a)

=== Docker Version ===
$(docker --version)

=== Docker Compose Version ===
$(docker-compose --version)

=== Disk Usage ===
$(df -h /)

=== Memory Usage ===
$(free -h)

=== Running Containers ===
$(docker-compose ps)

=== Recent Errors ===
$(docker-compose logs --tail=100 2>&1 | grep -i error)

=== Systemd Status ===
$(sudo systemctl status chatbot-docker.service --no-pager)
EOF

cat /tmp/diagnostic_report.txt
```

### Export Logs for Analysis

```bash
# Export all container logs
docker-compose logs > /tmp/docker-compose-logs.txt

# Export systemd logs
sudo journalctl -u chatbot-docker.service --no-pager > /tmp/systemd-logs.txt

# Export Nginx access logs
docker cp $(docker-compose ps -q nginx):/var/log/nginx/access.log /tmp/nginx-access.log

# Compress for sharing
tar czf /tmp/chatbot-diagnostic.tar.gz /tmp/*logs.txt /tmp/diagnostic_report.txt
```

---

## 🎯 Common Issues & Quick Fixes

| Issue | Quick Fix |
|-------|-----------|
| **Containers won't start** | `docker-compose restart` / Check logs: `docker-compose logs` |
| **502 Bad Gateway** | `docker-compose restart nginx backend` |
| **High memory usage** | `docker stats` / Reduce workers or cache |
| **Certificate expired** | `sudo certbot renew` / `docker-compose restart nginx` |
| **Can't connect to API** | Check firewall: `sudo ufw status` / `curl http://localhost/api/health` |
| **Database locked** | Restart backend: `docker-compose restart backend` |
| **Disk full** | Remove old logs: `docker system prune -a` |
| **Services auto-restart** | Check restart policy: `docker-compose ps --services` |

---

**Last Updated:** 2024  
**Maintained By:** DevOps Team

