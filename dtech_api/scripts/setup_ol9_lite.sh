#!/usr/bin/env bash
set -euo pipefail

# Lightweight zero-Docker setup for 1 GB RAM Oracle Linux 9 VMs (VM.Standard.E2.1.Micro).
# Runs FastAPI + Node SVG renderer + Caddy auto-HTTPS via systemd (~120 MB RAM total).
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

RUN_USER="${SUDO_USER:-$USER}"
SUDO=""
if [ "${EUID:-$(id -u)}" -ne 0 ]; then
    SUDO="sudo"
fi

echo "==> [1/6] Adding 2 GB swap FIRST to protect low-RAM installs..."
TOTAL_SWAP_MB="$(awk '/SwapTotal/ {printf "%d", $2/1024}' /proc/meminfo)"
if [ "$TOTAL_SWAP_MB" -lt 2048 ] && ! swapon --show | grep -q '/swapfile'; then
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
    $SUDO sysctl -w vm.swappiness=20 >/dev/null || true
    echo "    2 GB swapfile active."
else
    echo "    Swap OK (${TOTAL_SWAP_MB} MB)."
fi

echo "==> [2/6] Opening ports 80 and 443 in firewalld..."
if command -v firewall-cmd >/dev/null 2>&1 && $SUDO firewall-cmd --state >/dev/null 2>&1; then
    $SUDO firewall-cmd --permanent --add-service=http >/dev/null
    $SUDO firewall-cmd --permanent --add-service=https >/dev/null
    $SUDO firewall-cmd --permanent --add-port=443/udp >/dev/null
    $SUDO firewall-cmd --reload >/dev/null
fi

echo "==> [3/6] Installing Python, pip, Node.js, and git (low-memory dnf mode)..."
PY_BIN=""
if command -v python3.12 >/dev/null 2>&1; then
    PY_BIN="python3.12"
elif command -v python3.11 >/dev/null 2>&1; then
    PY_BIN="python3.11"
fi

PKGS=(git curl nodejs)
if [ -z "$PY_BIN" ]; then
    if $SUDO dnf --setopt=zchunk=False list available python3.12 >/dev/null 2>&1; then
        PKGS+=(python3.12 python3.12-pip)
        PY_BIN="python3.12"
    else
        PKGS+=(python3.11 python3.11-pip)
        PY_BIN="python3.11"
    fi
fi

$SUDO dnf install -y \
    --setopt=install_weak_deps=False \
    --setopt=zchunk=False \
    --setopt=max_parallel_downloads=1 \
    "${PKGS[@]}"
$SUDO dnf clean all >/dev/null 2>&1 || true

echo "==> [4/6] Installing Caddy static binary for automatic HTTPS..."
ARCH="$(uname -m)"
case "$ARCH" in
    x86_64|amd64) CADDY_ARCH="amd64" ;;
    aarch64|arm64) CADDY_ARCH="arm64" ;;
    *) echo "Unsupported CPU arch: $ARCH"; exit 1 ;;
esac

if [ ! -x /usr/local/bin/caddy ]; then
    CADDY_TMP="$(mktemp -d)"
    curl -fsSL "https://caddyserver.com/api/download?os=linux&arch=${CADDY_ARCH}" -o "${CADDY_TMP}/caddy"
    $SUDO install -m 0755 "${CADDY_TMP}/caddy" /usr/local/bin/caddy
    rm -rf "$CADDY_TMP"
    if command -v selinuxenabled >/dev/null 2>&1 && selinuxenabled 2>/dev/null; then
        $SUDO chcon -t bin_t /usr/local/bin/caddy || $SUDO restorecon /usr/local/bin/caddy || true
    fi
fi

echo "==> [5/6] Setting up Python virtualenv & checking .env..."
if [ ! -d "$ROOT_DIR/.venv" ]; then
    "$PY_BIN" -m venv "$ROOT_DIR/.venv"
fi
"$ROOT_DIR/.venv/bin/pip" install --no-cache-dir -q --upgrade pip
"$ROOT_DIR/.venv/bin/pip" install --no-cache-dir -q -r "$ROOT_DIR/requirements.txt"

if [ ! -f "$ROOT_DIR/.env" ]; then
    cp "$ROOT_DIR/.env.vps.example" "$ROOT_DIR/.env"
    sed -i 's/^UVICORN_WORKERS=.*/UVICORN_WORKERS=1/' "$ROOT_DIR/.env"
    echo ""
    echo "ACTION REQUIRED: Created $ROOT_DIR/.env from .env.vps.example."
    echo "Set your real GATEWAY_SECRET in $ROOT_DIR/.env, then re-run: bash scripts/setup_ol9_lite.sh"
    exit 1
fi
if grep -q 'REPLACE_WITH_YOUR_CLOUDFLARE_GATEWAY_SECRET' "$ROOT_DIR/.env"; then
    echo "ACTION REQUIRED: .env still contains the placeholder GATEWAY_SECRET."
    echo "Edit $ROOT_DIR/.env first, then re-run: bash scripts/setup_ol9_lite.sh"
    exit 1
fi

set -a
# shellcheck disable=SC1091
source "$ROOT_DIR/.env"
set +a
ORIGIN_DOMAIN="${ORIGIN_DOMAIN:-origin.dtech-services.co.za}"

echo "==> [6/6] Configuring systemd services (dtech-api + caddy)..."
$SUDO mkdir -p /etc/caddy /var/lib/caddy
$SUDO chown -R "$RUN_USER":"$RUN_USER" /var/lib/caddy

$SUDO tee /etc/caddy/Caddyfile >/dev/null <<EOF
${ORIGIN_DOMAIN} {
    encode zstd gzip

    header {
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "no-referrer"
        -Server
    }

    reverse_proxy 127.0.0.1:8080
}
EOF

$SUDO tee /etc/systemd/system/dtech-api.service >/dev/null <<EOF
[Unit]
Description=D-TECH CAPS Question API (FastAPI + Node SVG)
After=network.target

[Service]
Type=simple
User=${RUN_USER}
WorkingDirectory=${ROOT_DIR}
EnvironmentFile=${ROOT_DIR}/.env
Environment=PORT=8080
ExecStart=${ROOT_DIR}/.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8080 --workers \${UVICORN_WORKERS:-1} --proxy-headers --forwarded-allow-ips='*' --timeout-keep-alive 30
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

$SUDO tee /etc/systemd/system/caddy.service >/dev/null <<EOF
[Unit]
Description=Caddy HTTPS Reverse Proxy
After=network-online.target dtech-api.service
Wants=network-online.target

[Service]
Type=simple
User=${RUN_USER}
Environment=XDG_DATA_HOME=/var/lib/caddy
Environment=XDG_CONFIG_HOME=/var/lib/caddy
ExecStart=/usr/local/bin/caddy run --environ --config /etc/caddy/Caddyfile
ExecReload=/usr/local/bin/caddy reload --config /etc/caddy/Caddyfile --force
AmbientCapabilities=CAP_NET_BIND_SERVICE
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

$SUDO systemctl daemon-reload
$SUDO systemctl enable --now dtech-api caddy
$SUDO systemctl restart dtech-api caddy

for i in $(seq 1 15); do
    if curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
        echo "SUCCESS: Local API is healthy:"
        curl -sS http://127.0.0.1:8080/health
        echo ""
        exit 0
    fi
    sleep 2
done

echo "WARNING: dtech-api failed local health check. Recent logs:"
$SUDO journalctl -u dtech-api -n 30 --no-pager
exit 1
