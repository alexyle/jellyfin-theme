#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

BASE_URL="${JELLYFIN_URL:-http://localhost:8096}"
read -r -p "Nom du compte administrateur Jellyfin : " USERNAME
read -r -s -p "Mot de passe : " PASSWORD
echo

AUTH_HEADER='MediaBrowser Client="Theme Demo Setup", Device="Local", DeviceId="theme-demo-setup", Version="1.0.0"'
AUTH=$(python3 - "$USERNAME" "$PASSWORD" <<'PY' | curl -fsS -H "Authorization: $AUTH_HEADER" -H 'Content-Type: application/json' -d @- "$BASE_URL/Users/AuthenticateByName"
import json, sys
print(json.dumps({"Username": sys.argv[1], "Pw": sys.argv[2]}))
PY
)
TOKEN=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["AccessToken"])' <<<"$AUTH")
API="Authorization: MediaBrowser Client=\"Theme Demo Setup\", Device=\"Local\", DeviceId=\"theme-demo-setup\", Version=\"1.0.0\", Token=\"$TOKEN\""

JELLYFIN_BASE_URL="$BASE_URL" JELLYFIN_ACCESS_TOKEN="$TOKEN" python3 - <<'PY'
import json
import os
from urllib.request import Request, urlopen

base = os.environ["JELLYFIN_BASE_URL"]
token = os.environ["JELLYFIN_ACCESS_TOKEN"]
identity = 'MediaBrowser Client="Theme Demo Setup", Device="Local", DeviceId="theme-demo-setup", Version="1.0.0"'
headers = {"Authorization": identity + f', Token="{token}"'}
css = '@import url("https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/theme.css");'

request = Request(base + "/Branding/Configuration", headers=headers)
with urlopen(request, timeout=30) as response:
    branding = json.loads(response.read())
branding["CustomCss"] = css
request = Request(base + "/System/Configuration/branding", data=json.dumps(branding).encode(), headers={**headers, "Content-Type": "application/json"}, method="POST")
with urlopen(request, timeout=30) as response:
    response.read()
print("CSS enregistré dans Branding > Custom CSS.")
PY

add_library() {
  local name="$1" type="$2" path="$3"
  local current options
  current=$(curl -fsS -H "$API" "$BASE_URL/Library/VirtualFolders")
  if ! python3 -c 'import json,sys; raise SystemExit(0 if any(x["Name"].lower()==sys.argv[1].lower() for x in json.load(sys.stdin)) else 1)' "$name" <<<"$current"; then
    curl -fsS -o /dev/null -X POST -H "$API" \
      "$BASE_URL/Library/VirtualFolders?name=$(python3 -c 'import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))' "$name")&collectionType=$type&paths=$(python3 -c 'import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))' "/media/$path")&refreshLibrary=true"
  fi
  current=$(curl -fsS -H "$API" "$BASE_URL/Library/VirtualFolders")
  options=$(python3 -c 'import json,sys; x=next(x for x in json.load(sys.stdin) if x["Name"].lower()==sys.argv[1].lower()); o=x["LibraryOptions"]; o["EnableInternetProviders"]=False; print(json.dumps({"Id":x["ItemId"],"LibraryOptions":o}))' "$name" <<<"$current")
  curl -fsS -o /dev/null -X POST -H "$API" -H 'Content-Type: application/json' \
    --data "$options" "$BASE_URL/Library/VirtualFolders/LibraryOptions"
}

# Keep demo configuration idempotent and avoid duplicate libraries.
add_library "Films" movies Films
add_library "Séries" tvshows Series
add_library "Musique" music Musique
curl -fsS -o /dev/null -X POST -H "$API" "$BASE_URL/Library/Refresh"
echo "Bibliothèques Films, Séries et Musique configurées. Recharge Jellyfin pour voir les médias."
