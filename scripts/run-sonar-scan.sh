#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env; set +a

TOKEN=$(grep -o '"token":"[^"]*"' .sonar-token.json | head -1 | cut -d'"' -f4)
if [ -z "$TOKEN" ]; then
  echo "No token found in .sonar-token.json - run scripts/setup-sonar.sh first"
  exit 1
fi

echo "Running tests with coverage..."
MSYS_NO_PATHCONV=1 docker run --rm --network 2402893_default \
  -v "$(pwd)/app:/workspace/app" \
  -w /workspace \
  -e POSTGRES_HOST=db -e POSTGRES_DB="$POSTGRES_DB" -e POSTGRES_USER="$POSTGRES_USER" -e POSTGRES_PASSWORD="$POSTGRES_PASSWORD" \
  -e FLASK_SECRET_KEY=sonar-scan-secret -e SESSION_COOKIE_SECURE=false -e COVERAGE_FILE=/tmp/.coverage \
  2402893-app pytest app/tests --cov=app --cov-config=/workspace/app/.coveragerc --cov-report=xml:app/coverage.xml -q

echo "Running sonar-scanner..."
MSYS_NO_PATHCONV=1 docker run --rm --network 2402893_default \
  -v "$(pwd):/usr/src" \
  -w /usr/src \
  sonarsource/sonar-scanner-cli \
  -Dsonar.host.url=http://sonarqube:9000 \
  -Dsonar.token="$TOKEN"
