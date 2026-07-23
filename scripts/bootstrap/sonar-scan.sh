#!/bin/sh
set -e

TOKEN=$(grep -o '"token":"[^"]*"' /usr/src/.sonar-token.json | head -1 | cut -d'"' -f4)

sonar-scanner \
  -Dsonar.host.url=http://sonarqube:9000 \
  -Dsonar.token="$TOKEN"

exit 0
