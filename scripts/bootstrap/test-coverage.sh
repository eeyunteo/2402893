#!/bin/sh
# Runs the pytest suite with coverage, writing app/coverage.xml with paths
# relative to the project root (via app/.coveragerc's relative_files=True)
# so SonarQube's coverage sensor can resolve them against sonar.sources=app.
set -e

pytest app/tests --cov=app --cov-config=/workspace/app/.coveragerc --cov-report=xml:app/coverage.xml -q

exit 0
