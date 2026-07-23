#!/usr/bin/env bash
# Waits for SonarQube, changes the default admin/admin password to the
# required one via the Web API (Community Edition forces this on first
# login and has no bootstrap env var for it), and mints a scanner token.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env; set +a

SONAR_URL="http://127.0.0.1:9000"

echo "Waiting for SonarQube to report status UP..."
for _ in $(seq 1 60); do
  status=$(curl -s "$SONAR_URL/api/system/status" | grep -o '"status":"[A-Z]*"' || true)
  if [ "$status" = '"status":"UP"' ]; then
    echo "SonarQube is UP"
    break
  fi
  sleep 5
done

echo "Setting admin password..."
curl -s -u admin:admin -X POST "$SONAR_URL/api/users/change_password" \
  --data-urlencode "login=admin" \
  --data-urlencode "previousPassword=admin" \
  --data-urlencode "password=${SONARQUBE_ADMIN_PASSWORD}" \
  || echo "(password may already be set, continuing)"

echo "Minting scanner token..."
curl -s -u "admin:${SONARQUBE_ADMIN_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/revoke" \
  --data-urlencode "name=2402893-scanner-token" > /dev/null || true

curl -s -u "admin:${SONARQUBE_ADMIN_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/generate" \
  --data-urlencode "name=2402893-scanner-token" > .sonar-token.json

echo "Token saved to .sonar-token.json (gitignored)"
