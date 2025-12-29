#!/bin/bash

# Phase V Advanced Cloud Deployment
# Local Development Environment Cleanup Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "========================================"
echo "Phase V Advanced Cloud Deployment"
echo "Cleanup Script"
echo "========================================"
echo ""

read -p "⚠️  This will stop and remove all Docker containers. Continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo "Stopping Docker Compose services..."
docker-compose down -v

echo ""
echo "✓ Cleanup complete!"
echo ""
echo "To start again:"
echo "  ./docker/startup.sh"
echo ""
