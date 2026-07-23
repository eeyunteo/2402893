#!/bin/sh
# Creates the "2402893-webapp" repo on the live gitea service and pushes the
# project's own commit history into it. Runs against the bind-mounted
# project directory, so it reproduces the same result on any machine the
# project folder is copied to.
set -e

apk add --no-cache curl git >/dev/null 2>&1

until curl -sf http://gitea:3000/api/v1/version >/dev/null; do
  sleep 2
done

curl -s -u "$GITEA_ADMIN_USER:$GITEA_ADMIN_PASSWORD" -X POST http://gitea:3000/api/v1/user/repos \
  -H "Content-Type: application/json" \
  -d '{"name":"2402893-webapp","private":false,"default_branch":"main"}' >/dev/null || true

ENCODED_PW=$(printf '%s' "$GITEA_ADMIN_PASSWORD" | sed 's/@/%40/g')

cd /workspace
git config --global --add safe.directory /workspace
git remote remove gitea-local 2>/dev/null || true
git remote add gitea-local "http://${GITEA_ADMIN_USER}:${ENCODED_PW}@gitea:3000/${GITEA_ADMIN_USER}/2402893-webapp.git"
git push gitea-local main

exit 0
