#!/usr/bin/env bash
set -euo pipefail

DEMO_DIR="$(cd "$(dirname "$0")" && pwd)"
CONTAINER_NAME="jellyfin-theme-demo"
DOCKER=(docker)

if ! docker info >/dev/null 2>&1; then
  if sudo -n docker info >/dev/null 2>&1; then
    DOCKER=(sudo docker)
  else
    echo "Docker must be running, and this user needs access to its socket." >&2
    exit 1
  fi
fi

python3 "$DEMO_DIR/generate_media.py"

mkdir -p "$DEMO_DIR/config" "$DEMO_DIR/cache" /dev/shm/jellyfin-theme-demo-data /dev/shm/jellyfin-theme-demo-cache
if ! "${DOCKER[@]}" container inspect "$CONTAINER_NAME" >/dev/null 2>&1; then
  "${DOCKER[@]}" run -d --name "$CONTAINER_NAME" --restart unless-stopped \
    -p 127.0.0.1:8096:8096 \
    -e JELLYFIN_DATA_DIR=/jellyfin-data \
    -e JELLYFIN_CACHE_DIR=/jellyfin-cache \
    -v "$DEMO_DIR/config:/config" \
    -v /dev/shm/jellyfin-theme-demo-cache:/jellyfin-cache \
    -v "$DEMO_DIR/media:/media:ro" \
    -v /dev/shm/jellyfin-theme-demo-data:/jellyfin-data \
    jellyfin/jellyfin:latest >/dev/null
else
  "${DOCKER[@]}" start "$CONTAINER_NAME" >/dev/null || true
fi

for _ in $(seq 1 60); do
  if curl -fsS http://127.0.0.1:8096/health >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

if ! curl -fsS http://127.0.0.1:8096/health >/dev/null 2>&1; then
  echo "Jellyfin did not become ready. Check with: sudo docker logs $CONTAINER_NAME" >&2
  exit 1
fi

echo "Jellyfin est disponible sur http://localhost:8096"
echo "Termine l'assistant au premier lancement, puis ./configure.sh ajoutera les bibliothèques et le CSS dans Branding > Custom CSS."
