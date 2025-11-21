#!/bin/bash
# Start script for RAGX with proper Docker context

# Set Docker to use system socket (if Docker Desktop is installed)
export DOCKER_HOST=unix:///run/docker.sock

# Load environment variables from backend/.env if it exists
if [ -f "backend/.env" ]; then
    export $(grep -v '^#' backend/.env | xargs)
fi

# Use docker compose (v2) if available, fallback to docker-compose
if command -v docker &> /dev/null && docker compose version &> /dev/null; then
    docker compose up "$@"
else
    docker-compose up "$@"
fi

