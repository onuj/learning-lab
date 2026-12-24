#!/bin/bash
set -euo pipefail

dir=/home/openwebui/backups
file="$dir/open-webui-$(date +%F-%H%M).tar"

trap 'systemctl --user start open-webui' EXIT
systemctl --user stop open-webui

podman volume export open-webui-data -o "$file"
chmod 600 "$file"
find "$dir" -name 'open-webui-*.tar' -mtime +7 -delete
echo "Saved $file"
