#!/bin/sh
# Waits for SonarQube, changes the default admin/admin password to the
# required one (Community Edition forces this on first login and has no
# bootstrap env var for it, so it has to go through the Web API), and mints
# a scanner token, saved into the bind-mounted project dir for the
# sonar-scan step to pick up.
set -e

SONAR_URL="http://sonarqube:9000"

until [ "$(curl -s "$SONAR_URL/api/system/status" | grep -o '"status":"UP"')" = '"status":"UP"' ]; do
  sleep 5
done

curl -s -u admin:admin -X POST "$SONAR_URL/api/users/change_password" \
  --data-urlencode "login=admin" \
  --data-urlencode "previousPassword=admin" \
  --data-urlencode "password=${SONARQUBE_ADMIN_PASSWORD}" \
  || echo "password may already be set, continuing"

curl -s -u "admin:${SONARQUBE_ADMIN_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/revoke" \
  --data-urlencode "name=2402893-scanner-token" >/dev/null || true

curl -s -u "admin:${SONARQUBE_ADMIN_PASSWORD}" -X POST "$SONAR_URL/api/user_tokens/generate" \
  --data-urlencode "name=2402893-scanner-token" > /workspace/.sonar-token.json

exit 0
