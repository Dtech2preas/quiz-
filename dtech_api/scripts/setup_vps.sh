#!/usr/bin/env bash
set -euo pipefail

# Setup script for Oracle Linux 9 / RHEL 9 (dnf + firewalld) or Ubuntu 22.04/24.04 (apt + iptables).
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

SUDO=""
if [ "${EUID:-$(id -u)}" -ne 0 ]; then
    SUDO="sudo"
fi

echo "==> [1/5] Checking RAM and configuring 2 GB swap if needed..."
TOTAL_MEM_MB="$(awk '/MemTotal/ {printf "%d", $2/1024}' /proc/meminfo)"
if [ "$TOTAL_MEM_MB" -lt 2048 ] && ! swapon --show | grep -q '/swapfile'; then
    $SUDO fallocate -l 2G /swapfile || $SUDO dd if=/dev/zero of=/swapfile bs=1M count=2048
    $SUDO chmod 600 /swapfile
    if command -v selinuxenabled >/dev/null 2>&1 && selinuxenabled 2>/dev/null; then
        $SUDO chcon -t swapfile_t /swapfile || $SUDO restorecon /swapfile || true
    fi
    $SUDO mkswap /swapfile
    $SUDO swapon /swapfile
    if ! grep -q '^/swapfile ' /etc/fstab; then
        echo '/swapfile none swap sw 0 0' | $SUDO tee -a /etc/fstab >/dev/null
    fi
    echo "    2 GB swapfile enabled."
else
    echo "    Memory OK (${TOTAL_MEM_MB} MB) or swap already active."
fi

echo "==> [2/5] Opening ports 80 and 443..."
if command -v firewall-cmd >/dev/null 2>&1 && $SUDO firewall-cmd --state >/dev/null 2>&1; then
    $SUDO firewall-cmd --permanent --add-service=http >/dev/null
    $SUDO firewall-cmd --permanent --add-service=https >/dev/null
    $SUDO firewall-cmd --permanent --add-port=443/udp >/dev/null
    $SUDO firewall-cmd --reload >/dev/null
    echo "    Opened http, https, and 443/udp in firewalld."
else
    if command -v iptables >/dev/null 2>&1; then
        for port in 80 443; do
            if ! $SUDO iptables -C INPUT -p tcp --dport "$port" -m state --state NEW -j ACCEPT 2>/dev/null; then
                REJECT_LINE="$($SUDO iptables -L INPUT --line-numbers -n | awk '/REJECT|DROP/ {print $1; exit}')"
                if [ -n "${REJECT_LINE:-}" ]; then
                    $SUDO iptables -I INPUT "$REJECT_LINE" -m state --state NEW -p tcp --dport "$port" -j ACCEPT
                else
                    $SUDO iptables -A INPUT -m state --state NEW -p tcp --dport "$port" -j ACCEPT
                fi
            fi
        done
        if command -v netfilter-persistent >/dev/null 2>&1; then
            $SUDO netfilter-persistent save || true
        elif [ -d /etc/iptables ]; then
            $SUDO sh -c 'iptables-save > /etc/iptables/rules.v4' || true
        fi
    fi
    if command -v ufw >/dev/null 2>&1 && $SUDO ufw status | grep -q "Status: active"; then
        $SUDO ufw allow 80/tcp >/dev/null
        $SUDO ufw allow 443/tcp >/dev/null
        $SUDO ufw allow 443/udp >/dev/null
    fi
fi

echo "==> [3/5] Installing Docker & Compose plugin if missing..."
if ! command -v docker >/dev/null 2>&1; then
    if command -v dnf >/dev/null 2>&1; then
        $SUDO dnf install -y -q dnf-plugins-core git curl
        $SUDO dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
        $SUDO dnf install -y -q docker-ce docker-ce-cli containerd.io docker-compose-plugin
    else
        $SUDO apt-get update -qq
        if ! $SUDO apt-get install -y -qq docker.io docker-compose-v2; then
            curl -fsSL https://get.docker.com | $SUDO sh
        fi
    fi
    $SUDO systemctl enable --now docker
fi
if [ -n "$SUDO" ] && ! groups "$USER" | grep -q '\bdocker\b'; then
    $SUDO usermod -aG docker "$USER" || true
fi

DOCKER_CMD="docker"
if ! docker info >/dev/null 2>&1; then
    DOCKER_CMD="$SUDO docker"
fi

echo "==> [4/5] Checking .env configuration..."
if [ ! -f "$ROOT_DIR/.env" ]; then
    cp "$ROOT_DIR/.env.vps.example" "$ROOT_DIR/.env"
    if [ "$TOTAL_MEM_MB" -lt 1536 ]; then
        sed -i 's/^UVICORN_WORKERS=.*/UVICORN_WORKERS=1/' "$ROOT_DIR/.env"
        echo "    Adjusted UVICORN_WORKERS=1 for ${TOTAL_MEM_MB} MB RAM VM."
    fi
    echo ""
    echo "ACTION REQUIRED: Created $ROOT_DIR/.env from .env.vps.example."
    echo "Edit .env and set your real GATEWAY_SECRET, then re-run:"
    echo "  nano $ROOT_DIR/.env && bash scripts/setup_vps.sh"
    exit 1
fi
if grep -q 'REPLACE_WITH_YOUR_CLOUDFLARE_GATEWAY_SECRET' "$ROOT_DIR/.env"; then
    echo "ACTION REQUIRED: .env still contains the placeholder GATEWAY_SECRET."
    echo "Edit $ROOT_DIR/.env first, then re-run: bash scripts/setup_vps.sh"
    exit 1
fi

echo "==> [5/5] Building and starting API + Caddy HTTPS reverse proxy..."
$DOCKER_CMD compose up -d --build --remove-orphans

echo "    Waiting for local API health check..."
for i in $(seq 1 20); do
    if curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
        echo "SUCCESS: Local API is healthy:"
        curl -sS http://127.0.0.1:8080/health
        echo ""
        exit 0
    fi
    sleep 2
done

echo "WARNING: Containers started, but health check did not pass within 40s. Logs:"
$DOCKER_CMD compose logs --tail=40
exit 1
