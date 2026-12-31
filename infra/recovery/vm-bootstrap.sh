#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 9 ]]; then
  echo "Usage: $0 <git-url> <git-ref> <tenant-id> <client-id> <vm-fqdn> <key-vault-name> <admin-username> <vm-name> <session-secret-name>"
  exit 2
fi

GIT_URL="$1"
GIT_REF="$2"
TENANT_ID="$3"
CLIENT_ID="$4"
VM_FQDN="$5"
KEY_VAULT_NAME="$6"
ADMIN_USERNAME="$7"
VM_NAME="$8"
SESSION_SECRET_NAME="$9"
APP_ROOT="/opt/carved-rock"
APP_DIR="${APP_ROOT}/carved-rock"

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y git python3 python3-venv python3-pip curl debian-keyring debian-archive-keyring apt-transport-https

if ! command -v caddy >/dev/null 2>&1; then
  curl -1sLf "https://dl.cloudsmith.io/public/caddy/stable/gpg.key" |
    gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf "https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt" |
    tee /etc/apt/sources.list.d/caddy-stable.list >/dev/null
  apt-get update
  apt-get install -y caddy
fi

rm -rf "${APP_ROOT}"
git clone --branch "${GIT_REF}" --depth 1 "${GIT_URL}" "${APP_ROOT}"

python3 -m venv "${APP_DIR}/.venv"
"${APP_DIR}/.venv/bin/pip" install --upgrade pip
"${APP_DIR}/.venv/bin/pip" install -r "${APP_DIR}/requirements.txt"

cat > /etc/carved-rock.env <<EOF
SSO_ENABLED=true
ENTRA_TENANT_ID=${TENANT_ID}
ENTRA_CLIENT_ID=${CLIENT_ID}
ENTRA_REDIRECT_URI=https://${VM_FQDN}/auth/callback
PUBLIC_BASE_URL=https://${VM_FQDN}
KEY_VAULT_NAME=${KEY_VAULT_NAME}
KEY_VAULT_SECRET_NAME=entra-client-secret
KEY_VAULT_SESSION_SECRET_NAME=${SESSION_SECRET_NAME}
EOF

chmod 600 /etc/carved-rock.env

cat > /etc/systemd/system/carved-rock.service <<EOF
[Unit]
Description=Carved Rock Flask application
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=${ADMIN_USERNAME}
Group=${ADMIN_USERNAME}
WorkingDirectory=${APP_DIR}
EnvironmentFile=/etc/carved-rock.env
ExecStart=${APP_DIR}/.venv/bin/gunicorn --bind 127.0.0.1:8000 --workers 1 --preload --timeout 120 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

cat > /etc/caddy/Caddyfile <<EOF
${VM_FQDN} {
    reverse_proxy 127.0.0.1:8000
}
EOF

chown -R "${ADMIN_USERNAME}:${ADMIN_USERNAME}" "${APP_ROOT}"
systemctl daemon-reload
systemctl enable carved-rock.service
systemctl restart carved-rock.service
systemctl enable caddy
systemctl restart caddy

for attempt in {1..12}; do
  if curl --fail --silent "http://127.0.0.1:8000/healthz"; then
    exit 0
  fi
  sleep 5
done

echo "${VM_NAME} failed its local health check."
journalctl -u carved-rock.service -n 100 --no-pager
exit 1
