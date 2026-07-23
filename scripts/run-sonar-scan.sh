#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

TOKEN=$(grep -o '"token":"[^"]*"' .sonar-token.json | head -1 | cut -d'"' -f4)
if [ -z "$TOKEN" ]; then
  echo "No token found in .sonar-token.json - run scripts/setup-sonar.sh first"
  exit 1
fi

NETWORK=$(docker compose ps -q sonarqube | xargs docker inspect -f '{{range $k,$v := .NetworkSettings.Networks}}{{$k}}{{end}}')

MSYS_NO_PATHCONV=1 docker run --rm --network "$NETWORK" \
  -v "$(pwd):/usr/src" \
  -w /usr/src \
  sonarsource/sonar-scanner-cli \
  -Dsonar.host.url=http://sonarqube:9000 \
  -Dsonar.token="$TOKEN"
