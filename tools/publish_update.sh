#!/bin/bash
# Publishes a content update that installed games download by themselves (no reinstall).
# Usage: tools/publish_update.sh   (bumps version.txt, exports the packs, writes jogar/update.json)
set -e
cd "$(dirname "$0")/.."
V=$(( $(cat version.txt) + 1 ))
echo $V > version.txt
godot --headless --import >/dev/null 2>&1 || true
godot --headless --export-pack "Android" jogar/vortice_android.pck
godot --headless --export-pack "Windows Desktop" jogar/vortice_windows.pck
cat > jogar/update.json <<JSON
{"version": $V,
 "pck_android": "https://raw.githubusercontent.com/uchihadam3/vortice/main/jogar/vortice_android.pck",
 "pck_windows": "https://raw.githubusercontent.com/uchihadam3/vortice/main/jogar/vortice_windows.pck",
 "pck": "https://raw.githubusercontent.com/uchihadam3/vortice/main/jogar/vortice_android.pck"}
JSON
echo "update $V ready: commit and push jogar/"
