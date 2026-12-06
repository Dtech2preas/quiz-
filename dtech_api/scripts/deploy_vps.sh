#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

DOCKER_CMD="docker"
if ! docker info >/dev/null 2>&1; then
    DOCKER_CMD="sudo docker"
fi

echo "==> Pulling latest main..."
git pull --ff-only

echo "==> Rebuilding and restarting containers..."
$DOCKER_CMD compose up -d --build --remove-orphans
$DOCKER_CMD image prune -f >/dev/null 2>&1 || true

for i in $(seq 1 15); do
    if curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
        echo "OK: $(curl -sS http://127.0.0.1:8080/health)"
        exit 0
    fi
    sleep 2
done

echo "WARNING: Health check timed out after 30s."
$DOCKER_CMD compose logs --tail=40 api
exit 1
