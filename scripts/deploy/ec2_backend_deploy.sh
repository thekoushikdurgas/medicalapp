#!/usr/bin/env bash
set -euo pipefail

: "${DEPLOY_SHA:?DEPLOY_SHA is required}"

REPO_DIR="/opt/pharmacyfantasy"
COMPOSE_FILE="docker-compose.staging.yml"
CERT_MARKER="/etc/letsencrypt/live/pharmacyfantasy-api/fullchain.pem"

cd "${REPO_DIR}"

git fetch origin "${DEPLOY_SHA}"
git checkout --detach "${DEPLOY_SHA}"

docker compose -f "${COMPOSE_FILE}" build backend worker
docker compose -f "${COMPOSE_FILE}" up -d postgres redis
docker compose -f "${COMPOSE_FILE}" run --rm backend alembic upgrade head
docker compose -f "${COMPOSE_FILE}" up -d backend worker
# Recreate Nginx after backend so it re-resolves the Compose DNS name.
# A leftover Nginx container keeps the previous backend IP and returns 502.
docker compose -f "${COMPOSE_FILE}" up -d --force-recreate nginx

health_url="http://127.0.0.1/health"
curl_extra=()
if docker compose -f "${COMPOSE_FILE}" exec -T nginx test -f "${CERT_MARKER}" 2>/dev/null; then
  health_url="https://127.0.0.1/health"
  curl_extra=(-k)
fi

health_is_200() {
  local code
  code="$(curl -sS --max-redirs 0 -o /dev/null -w "%{http_code}" "${curl_extra[@]}" "${health_url}" || true)"
  [[ "${code}" == "200" ]]
}

attempts=30
sleep_seconds=2
for ((i = 1; i <= attempts; i++)); do
  if health_is_200; then
    exit 0
  fi
  sleep "${sleep_seconds}"
done

echo "Health check failed: ${health_url} did not return HTTP 200" >&2
exit 1