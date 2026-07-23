#!/bin/sh
# Runs as a one-shot container sharing the gitea-data volume with the live
# gitea service. This is the same CLI operation "docker exec gitea gitea
# admin user create ..." performs, just invoked from a fresh container
# instead, so it works with plain `docker compose up` (no docker socket
# access needed).
set -e

gitea admin user create \
  --username "$GITEA_ADMIN_USER" \
  --password "$GITEA_ADMIN_PASSWORD" \
  --email "$GITEA_ADMIN_EMAIL" \
  --admin --must-change-password=false \
  || echo "admin user probably already exists, continuing"

exit 0
