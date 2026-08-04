#!/usr/bin/env bash
#
# One-click deployment for the VitalAI pneumonia screening assistant.
#
# Usage:
#   ./deploy.sh            # build images and start the stack
#   ./deploy.sh down       # stop and remove the stack
#   ./deploy.sh logs       # follow service logs
#
# Requirements: Docker Engine with the Compose plugin (docker compose v2).
# Target envelope: single node, 64 GB RAM / 4-core CPU, GPU optional.
#
# Licensed under the Apache License, Version 2.0.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

FRONTEND_PORT="${FRONTEND_PORT:-8080}"
MODEL_PORT="${MODEL_PORT:-7891}"

# Resolve the docker compose command (v2 plugin preferred).
if docker compose version >/dev/null 2>&1; then
  COMPOSE="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE="docker-compose"
else
  echo "ERROR: Docker Compose is required. Install Docker Desktop or the compose plugin." >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "ERROR: Docker daemon is not running. Please start Docker and retry." >&2
  exit 1
fi

# Load optional Gemini settings from .env.local if present (server-side only).
if [[ -f ".env.local" ]]; then
  echo "Loading configuration from .env.local ..."
  set -a
  # shellcheck disable=SC1091
  source .env.local
  set +a
fi

case "${1:-up}" in
  down)
    echo "Stopping VitalAI stack ..."
    $COMPOSE down
    ;;
  logs)
    $COMPOSE logs -f
    ;;
  up|"")
    echo "Building and starting VitalAI (this can take a few minutes on first run) ..."
    $COMPOSE up --build -d

    echo
    echo "VitalAI is starting up."
    echo "  Web dashboard : http://localhost:${FRONTEND_PORT}"
    echo "  Model API     : http://localhost:${MODEL_PORT}/api/health"
    echo
    echo "First-time model load may take ~30s. Follow logs with: ./deploy.sh logs"
    ;;
  *)
    echo "Usage: ./deploy.sh [up|down|logs]" >&2
    exit 1
    ;;
esac
