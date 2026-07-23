#!/usr/bin/env bash
# Generates a self-signed TLS cert for https://127.0.0.1/ using a throwaway
# openssl container, so no host openssl install is required.
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p nginx/certs

MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd)/nginx/certs:/certs" alpine/openssl req \
  -x509 -newkey rsa:2048 -nodes -days 365 \
  -keyout /certs/server.key -out /certs/server.crt \
  -subj "/CN=127.0.0.1" \
  -addext "subjectAltName=IP:127.0.0.1"

echo "Generated nginx/certs/server.crt and nginx/certs/server.key"
