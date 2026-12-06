#!/usr/bin/env bash
# Installiert/aktualisiert den systemd-Dienst fuer den 3D-Viewer.
# Aufruf: sudo bash deploy/install.sh
set -euo pipefail

SERVICE_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/windkanal-viewer.service"
SERVICE_DST="/etc/systemd/system/windkanal-viewer.service"

cp "$SERVICE_SRC" "$SERVICE_DST"
systemctl daemon-reload
systemctl enable windkanal-viewer.service
systemctl restart windkanal-viewer.service
sleep 1
systemctl --no-pager status windkanal-viewer.service
