#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID -ne 0 ]]; then
  echo "Run with sudo: sudo ./install.sh"
  exit 1
fi
APP_DIR="/opt/nexus-os"
NEXUS_USER="${SUDO_USER:-pi}"
apt-get update
apt-get install -y python3 python3-venv python3-pip iproute2 iputils-ping dnsutils curl
mkdir -p "$APP_DIR"
cp -r app.py templates static "$APP_DIR/"
python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install --upgrade pip
"$APP_DIR/venv/bin/pip" install flask werkzeug
PASS="$(python3 - <<'PY'
import secrets
print(secrets.token_urlsafe(16))
PY
)"
cat > "$APP_DIR/.env" <<EOF
NEXUS_USER=nexus
NEXUS_PASSWORD=$PASS
EOF
chmod 600 "$APP_DIR/.env"
cat > /etc/systemd/system/nexus.service <<EOF
[Unit]
Description=Nexus OS Web UI
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/venv/bin/python $APP_DIR/app.py
Restart=on-failure
RestartSec=3
User=$NEXUS_USER
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ProtectHome=true
ReadWritePaths=$APP_DIR

[Install]
WantedBy=multi-user.target
EOF
chown -R "$NEXUS_USER":"$NEXUS_USER" "$APP_DIR"
systemctl daemon-reload
systemctl enable --now nexus.service
IP="$(hostname -I | awk '{print $1}')"
echo
echo "Nexus OS web UI installed."
echo "Open: http://$IP:8080"
echo "Username: nexus"
echo "Password: $PASS"
echo "Save this password. Keep the Pi on a trusted network."
