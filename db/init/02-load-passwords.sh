#!/bin/bash
# Runs automatically as part of postgres's docker-entrypoint-initdb.d
# mechanism, inside the db container, where this whole directory is mounted
# at /docker-entrypoint-initdb.d.
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -c "\copy common_passwords(password) FROM '/docker-entrypoint-initdb.d/100k-most-used-passwords-NCSC.txt'"
