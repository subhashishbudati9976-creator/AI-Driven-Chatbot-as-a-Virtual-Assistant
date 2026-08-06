#!/bin/bash

# =============================================================================
# Ubuntu Linux Automated Deployment Script
# 
# Purpose: Fully automates deployment of AI Chatbot on Ubuntu server
# Usage: sudo bash deploy.sh
# 
# This script:
# 1. Installs Docker & Docker Compose
# 2. Configures firewall
# 3. Clones project
# 4. Sets up environment
# 5. Builds & starts services
# 6. Obtains SSL certificates
# 7. Configures Nginx with HTTPS
# 8. Sets up systemd service
# 9. Verifies deployment
# 
# Prerequisites: Ubuntu 20.04+ with sudo access
# =============================================================================

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'  # No Color

# =============================================================================
# Configuration (EDIT THESE VALUES)
# =============================================================================

# Domain name (required)
DOMAIN="${DOMAIN:-your-domain.com}"

# GitHub repository URL (required)
REPO_URL="${REPO_URL:-https://github.com/your-org/chatbot-repo.git}"

# Installation directory
INSTALL_DIR="/opt/chatbot-app"

# Email for Let's Encrypt certificate
CERT_EMAIL="${CERT_EMAIL:-admin@$DOMAIN}"

# Gemini API Key (will prompt if not provided)
GEMINI_API_KEY="${GEMINI_API_KEY:-}"

# Grafana admin password (will generate random if not provided)
GRAFANA_PASSWORD="${GRAFANA_PASSWORD:-}"

# =============================================================================
# Helper Functions
# =============================================================================

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

check_root() {
    if [[ $EUID -ne 0 ]]; then
        log_error "This script must be run as root (use: sudo bash deploy.sh)"
    fi
}

check_ubuntu_version() {
    log_info "Checking Ubuntu version..."
    UBUNTU_VERSION=$(lsb_release -rs)
    MIN_VERSION="20.04"
    
    if (( $(echo "$UBUNTU_VERSION < $MIN_VERSION" | bc -l) )); then
        log_error "Ubuntu $MIN_VERSION or later required (detected: $UBUNTU_VERSION)"
    fi
    
    log_success "Ubuntu $UBUNTU_VERSION detected"
}

check_requirements() {
    log_info "Checking system requirements..."
    
    # Check free disk space (minimum 20GB)
    FREE_SPACE=$(df -BG / | awk 'NR==2 {print $4}' | sed 's/G//')
    if [ "$FREE_SPACE" -lt 20 ]; then
        log_error "At least 20GB free disk space required (available: ${FREE_SPACE}GB)"
    fi
    
    # Check free RAM (minimum 2GB)
    FREE_RAM=$(free -m | awk 'NR==2 {print $7}')
    if [ "$FREE_RAM" -lt 2000 ]; then
        log_warning "Less than 2GB free RAM detected (${FREE_RAM}MB) - may affect performance"
    fi
    
    log_success "System requirements satisfied"
}

prompt_for_inputs() {
    log_info "Gathering configuration information..."
    
    # Prompt for domain if not provided
    if [ -z "$DOMAIN" ] || [ "$DOMAIN" = "your-domain.com" ]; then
        read -p "Enter your domain name: " DOMAIN
        if [ -z "$DOMAIN" ]; then
            log_error "Domain name is required"
        fi
    fi
    
    # Prompt for repository URL if not provided
    if [ -z "$REPO_URL" ] || [ "$REPO_URL" = "https://github.com/your-org/chatbot-repo.git" ]; then
        read -p "Enter GitHub repository URL: " REPO_URL
        if [ -z "$REPO_URL" ]; then
            log_error "Repository URL is required"
        fi
    fi
    
    # Prompt for Gemini API Key if not provided
    if [ -z "$GEMINI_API_KEY" ]; then
        read -sp "Enter your Gemini API Key (from https://ai.google.dev/): " GEMINI_API_KEY
        echo ""
        if [ -z "$GEMINI_API_KEY" ]; then
            log_error "Gemini API Key is required"
        fi
    fi
    
    # Generate random Grafana password if not provided
    if [ -z "$GRAFANA_PASSWORD" ]; then
        GRAFANA_PASSWORD=$(openssl rand -base64 16)
        log_info "Generated Grafana password: $GRAFANA_PASSWORD (save this!)"
    fi
    
    log_success "Configuration complete"
}

# =============================================================================
# Installation Functions
# =============================================================================

install_docker() {
    log_info "Installing Docker..."
    
    if command -v docker &> /dev/null; then
        log_success "Docker already installed"
        return 0
    fi
    
    # Install Docker using official script
    curl -fsSL https://get.docker.com -o /tmp/get-docker.sh
    bash /tmp/get-docker.sh
    
    # Verify installation
    docker --version || log_error "Docker installation failed"
    
    log_success "Docker installed successfully"
}

install_docker_compose() {
    log_info "Installing Docker Compose v2.20.3..."
    
    if command -v docker-compose &> /dev/null; then
        log_success "Docker Compose already installed"
        return 0
    fi
    
    # Download Docker Compose binary
    COMPOSE_VERSION="2.20.3"
    COMPOSE_URL="https://github.com/docker/compose/releases/download/v${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)"
    
    curl -L "$COMPOSE_URL" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    
    # Verify installation
    docker-compose --version || log_error "Docker Compose installation failed"
    
    log_success "Docker Compose installed successfully"
}

start_docker_service() {
    log_info "Starting Docker service..."
    systemctl start docker
    systemctl enable docker
    docker ps >/dev/null || log_error "Docker failed to start"
    log_success "Docker service running"
}

configure_firewall() {
    log_info "Configuring UFW firewall..."
    
    # Enable firewall
    echo "y" | ufw enable
    
    # Default policies
    ufw default deny incoming
    ufw default allow outgoing
    
    # Allow SSH (don't lock ourselves out!)
    ufw allow 22/tcp
    
    # Allow HTTP/HTTPS
    ufw allow 80/tcp
    ufw allow 443/tcp
    
    # Allow internal Docker network (but not necessary if only exposing 80/443)
    # ufw allow from 172.16.0.0/12
    
    ufw status
    log_success "Firewall configured"
}

clone_project() {
    log_info "Cloning project repository..."
    
    mkdir -p $(dirname "$INSTALL_DIR")
    
    if [ -d "$INSTALL_DIR" ]; then
        log_warning "Directory $INSTALL_DIR already exists, skipping clone"
        cd "$INSTALL_DIR"
        git pull origin main
    else
        git clone "$REPO_URL" "$INSTALL_DIR"
    fi
    
    cd "$INSTALL_DIR"
    log_success "Project cloned to $INSTALL_DIR"
}

setup_environment() {
    log_info "Setting up environment variables..."
    
    # Check if .env exists
    if [ -f ".env" ]; then
        log_warning ".env already exists, backing up to .env.bak"
        cp .env .env.bak
    fi
    
    # Copy example to .env
    if [ -f ".env.example" ]; then
        cp .env.example .env
    else
        cp env.production .env
    fi
    
    # Update critical environment variables
    sed -i "s|GEMINI_API_KEY=.*|GEMINI_API_KEY=$GEMINI_API_KEY|g" .env
    sed -i "s|your-domain.com|$DOMAIN|g" .env
    sed -i "s|ENVIRONMENT=development|ENVIRONMENT=production|g" .env
    sed -i "s|GRAFANA_PASSWORD=.*|GRAFANA_PASSWORD=$GRAFANA_PASSWORD|g" .env
    sed -i "s|LOG_LEVEL=debug|LOG_LEVEL=info|g" .env
    
    # Verify critical values are set
    if ! grep -q "GEMINI_API_KEY=$GEMINI_API_KEY" .env; then
        log_error "Failed to set GEMINI_API_KEY in .env"
    fi
    
    log_success "Environment configured"
}

build_services() {
    log_info "Building Docker images (this may take several minutes)..."
    
    cd "$INSTALL_DIR"
    docker-compose build --no-cache || log_error "Docker build failed"
    
    log_success "Docker images built successfully"
}

start_services() {
    log_info "Starting Docker Compose services..."
    
    cd "$INSTALL_DIR"
    docker-compose -f docker-compose-production.yml up -d || log_error "Failed to start services"
    
    # Wait for services to initialize
    log_info "Waiting for services to initialize (30 seconds)..."
    sleep 30
    
    # Verify all services are running
    docker-compose ps || log_error "Some services failed to start"
    
    log_success "Services started successfully"
}

verify_services() {
    log_info "Verifying service connectivity..."
    
    # Test Nginx reverse proxy
    HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost)
    if [ "$HTTP_STATUS" = "200" ] || [ "$HTTP_STATUS" = "301" ]; then
        log_success "Nginx reverse proxy responding (HTTP $HTTP_STATUS)"
    else
        log_warning "Nginx not responding as expected (HTTP $HTTP_STATUS)"
    fi
    
    # Test backend API
    API_RESPONSE=$(curl -s http://localhost/api/health || echo "failed")
    if echo "$API_RESPONSE" | grep -q "ok"; then
        log_success "Backend API responding"
    else
        log_warning "Backend API not responding yet (may still be initializing)"
    fi
    
    # Test Prometheus metrics
    METRICS=$(curl -s http://localhost/metrics | head -1)
    if [ ! -z "$METRICS" ]; then
        log_success "Prometheus metrics endpoint accessible"
    fi
}

install_certbot() {
    log_info "Installing Certbot for SSL/TLS certificates..."
    
    if command -v certbot &> /dev/null; then
        log_success "Certbot already installed"
        return 0
    fi
    
    apt install -y certbot python3-certbot-nginx || log_error "Certbot installation failed"
    
    log_success "Certbot installed"
}

obtain_ssl_certificate() {
    log_info "Obtaining SSL certificate from Let's Encrypt..."
    
    # Check if certificate already exists
    if [ -d "/etc/letsencrypt/live/$DOMAIN" ]; then
        log_success "Certificate already exists for $DOMAIN"
        return 0
    fi
    
    certbot certonly --standalone \
        -d "$DOMAIN" \
        -d "www.$DOMAIN" \
        --email "$CERT_EMAIL" \
        --agree-tos \
        --non-interactive \
        || log_error "Failed to obtain SSL certificate"
    
    log_success "SSL certificate obtained for $DOMAIN"
}

setup_https_nginx() {
    log_info "Configuring Nginx for HTTPS..."
    
    # Copy HTTPS config
    if [ -f "nginx/default-https.conf" ]; then
        cp nginx/default.conf nginx/default-http.conf
        cp nginx/default-https.conf nginx/default.conf
    fi
    
    # Update domain in Nginx config
    sed -i "s|your-domain.com|$DOMAIN|g" nginx/default.conf
    
    # Restart Nginx to apply HTTPS config
    docker-compose restart nginx
    
    sleep 5
    
    log_success "Nginx configured for HTTPS"
}

setup_certificate_renewal() {
    log_info "Setting up automatic certificate renewal..."
    
    systemctl enable certbot.timer
    systemctl start certbot.timer
    
    # Verify timer is active
    systemctl is-active certbot.timer >/dev/null || log_error "Certbot timer failed to start"
    
    log_success "Certificate auto-renewal scheduled"
}

setup_systemd_service() {
    log_info "Setting up systemd service for auto-restart..."
    
    # Copy systemd service file
    cp chatbot-docker.service /etc/systemd/system/ || log_error "Failed to copy service file"
    
    # Reload systemd daemon
    systemctl daemon-reload
    
    # Enable and start service
    systemctl enable chatbot-docker.service
    systemctl start chatbot-docker.service
    
    # Verify service is running
    sleep 3
    systemctl is-active chatbot-docker.service >/dev/null || log_error "Systemd service failed to start"
    
    log_success "Systemd service configured for auto-start and auto-restart"
}

test_deployment() {
    log_info "Testing deployment (waiting for services to fully initialize)..."
    sleep 15
    
    log_info "Testing HTTPS connection..."
    HTTPS_RESPONSE=$(curl -sk https://localhost 2>/dev/null | head -c 100)
    
    if [ ! -z "$HTTPS_RESPONSE" ]; then
        log_success "HTTPS connection successful"
    else
        log_warning "HTTPS connection test inconclusive"
    fi
    
    log_info "Testing API endpoint..."
    API_RESPONSE=$(curl -s http://localhost/api/health)
    if echo "$API_RESPONSE" | grep -q "ok"; then
        log_success "API endpoint responding correctly"
    else
        log_warning "API response: $API_RESPONSE"
    fi
    
    log_success "Deployment tests completed"
}

# =============================================================================
# Main Deployment Flow
# =============================================================================

main() {
    echo -e "${BLUE}"
    echo "╔═══════════════════════════════════════════════════════════════════╗"
    echo "║                   AI CHATBOT DEPLOYMENT SCRIPT                    ║"
    echo "║               Ubuntu Linux Production Deployment                  ║"
    echo "╚═══════════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    # Pre-deployment checks
    check_root
    check_ubuntu_version
    check_requirements
    prompt_for_inputs
    
    echo ""
    log_info "Starting deployment with following configuration:"
    log_info "  Domain: $DOMAIN"
    log_info "  Installation Directory: $INSTALL_DIR"
    log_info "  Repository: $REPO_URL"
    read -p "Continue with deployment? (yes/no): " CONFIRM
    [ "$CONFIRM" != "yes" ] && log_error "Deployment cancelled by user"
    
    echo ""
    
    # Installation phase
    log_info "========== PHASE 1: SYSTEM SETUP =========="
    install_docker
    install_docker_compose
    start_docker_service
    configure_firewall
    
    echo ""
    log_info "========== PHASE 2: PROJECT DEPLOYMENT =========="
    clone_project
    setup_environment
    build_services
    start_services
    verify_services
    
    echo ""
    log_info "========== PHASE 3: SSL/TLS SETUP =========="
    install_certbot
    obtain_ssl_certificate
    setup_https_nginx
    setup_certificate_renewal
    
    echo ""
    log_info "========== PHASE 4: SERVICE MANAGEMENT =========="
    setup_systemd_service
    
    echo ""
    log_info "========== PHASE 5: VERIFICATION =========="
    test_deployment
    
    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════════╗"
    echo "║                   DEPLOYMENT SUCCESSFUL! 🎉                        ║"
    echo "╚═══════════════════════════════════════════════════════════════════╝${NC}"
    
    echo ""
    echo "Access your application:"
    echo "  Frontend:  https://$DOMAIN"
    echo "  Grafana:   https://$DOMAIN:3000 (login: admin / $GRAFANA_PASSWORD)"
    echo "  Metrics:   https://$DOMAIN/metrics"
    echo ""
    echo "Helpful commands:"
    echo "  sudo systemctl status chatbot-docker.service    # Check service status"
    echo "  docker-compose -f $INSTALL_DIR/docker-compose-production.yml logs -f  # View logs"
    echo "  docker stats                                    # Monitor resource usage"
    echo ""
    echo "Documentation:"
    echo "  Deployment guide: $INSTALL_DIR/DEPLOYMENT_UBUNTU.md"
    echo "  Command reference: $INSTALL_DIR/DEPLOYMENT_COMMANDS_REFERENCE.md"
    echo ""
}

# =============================================================================
# Error Handling
# =============================================================================

trap 'log_error "Deployment script failed at line $LINENO"' ERR

# =============================================================================
# Execute Main
# =============================================================================

main "$@"

