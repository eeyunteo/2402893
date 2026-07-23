#!/usr/bin/env bash
# Idempotent: creates the Gitea admin user (Q3) and a repo to push into.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env; set +a

echo "Creating Gitea admin user..."
docker compose exec -T -u git gitea gitea admin user create \
  --username "$GITEA_ADMIN_USER" \
  --password "$GITEA_ADMIN_PASSWORD" \
  --email "$GITEA_ADMIN_EMAIL" \
  --admin --must-change-password=false \
  || echo "(admin user probably already exists, continuing)"

echo "Creating repo 2402893-webapp..."
curl -s -u "$GITEA_ADMIN_USER:$GITEA_ADMIN_PASSWORD" \
  -X POST "http://127.0.0.1:3000/api/v1/user/repos" \
  -H "Content-Type: application/json" \
  -d '{"name":"2402893-webapp","private":false,"default_branch":"main"}' \
  || true

echo "Done. Clone/push URL: http://127.0.0.1:3000/${GITEA_ADMIN_USER}/2402893-webapp.git"
