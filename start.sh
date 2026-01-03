#!/bin/bash
set -e

cd "$(dirname "$0")"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log() { echo -e "${GREEN}[INFO]${NC} $1"; }
warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
error() { echo -e "${RED}[ERROR]${NC} $1"; exit 1; }

# Check Docker
command -v docker >/dev/null 2>&1 || error "Docker not installed"
command -v docker-compose >/dev/null 2>&1 || command -v docker compose >/dev/null 2>&1 || error "Docker Compose not installed"

# Check NVIDIA Docker (optional)
if command -v nvidia-smi >/dev/null 2>&1; then
    log "NVIDIA GPU detected"
    docker info 2>/dev/null | grep -q "nvidia" && log "NVIDIA Docker runtime available"
fi

# Create directories
mkdir -p data results algorithms logs

# Copy .env if not exists
[ ! -f .env ] && cp .env.example .env && log "Created .env from .env.example"

# Parse arguments
ACTION=${1:-up}
case "$ACTION" in
    build)
        log "Building Docker image..."
        docker compose build --no-cache
        ;;
    up|start)
        log "Starting Lean services..."
        docker compose up -d
        log "Services started!"
        echo ""
        echo "  UI:  http://localhost:80"
        echo "  API: http://localhost:8000/docs"
        echo "  MCP: http://localhost:8001"
        ;;
    down|stop)
        log "Stopping services..."
        docker compose down
        ;;
    logs)
        docker compose logs -f
        ;;
    push)
        log "Pushing to DockerHub..."
        docker push neosun/lean:latest
        ;;
    *)
        echo "Usage: $0 {build|up|down|logs|push}"
        exit 1
        ;;
esac
