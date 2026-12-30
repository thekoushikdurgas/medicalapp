#!/usr/bin/env bash
set -euo pipefail

# Bootstrap & deploy Pharmacy Fantasy Backend on AWS EC2 t3a.micro (Ubuntu 22.04/24.04)
REPO_DIR="${REPO_DIR:-/opt/pharmacyfantasy}"
COMPOSE_FILE="deploy/ec2/docker-compose.ec2.yml"

echo "==> 1. Ensuring 2 GB swapfile (essential for t3a.micro 1 GB RAM)"
if ! swapon --show | grep -q '/swapfile'; then
  sudo fallocate -l 2G /swapfile || sudo dd if=/dev/zero of=/swapfile bs=1M count=2048
  sudo chmod 600 /swapfile
  sudo mkswap /swapfile
  sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
  echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/99-pf-swap.conf >/dev/null
  sudo sysctl -p /etc/sysctl.d/99-pf-swap.conf
fi

echo "==> 2. Checking Docker & Docker Compose plugin"
if ! command -v docker >/dev/null 2>&1; then
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER"
fi

cd "$REPO_DIR"
if [ ! -f .env ]; then
  echo "ERROR: $REPO_DIR/.env not found. Copy deploy/ec2/.env.production.example to .env and fill in secrets."
  exit 1
fi

echo "==> 3. Building and starting PostgreSQL + FastAPI + Caddy"
docker compose --env-file .env -f "$COMPOSE_FILE" up -d --build

echo "==> 4. Running Alembic database migrations"
docker compose --env-file .env -f "$COMPOSE_FILE" exec -T backend alembic upgrade head

echo "==> 5. Checking /health"
curl -fsS http://127.0.0.1:8000/health || docker compose --env-file .env -f "$COMPOSE_FILE" exec -T backend python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/health').read().decode())"
echo "==> Done."
