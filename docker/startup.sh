#!/bin/bash

# Phase V Advanced Cloud Deployment
# Local Development Environment Startup Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "Phase V Advanced Cloud Deployment"
echo "Local Development Environment Startup"
echo "========================================"
echo ""

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "ERROR: Docker is not installed"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "ERROR: Docker Compose is not installed"
    exit 1
fi

cd "$PROJECT_ROOT"

# Load environment
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo "⚠️  Edit .env with your configuration if needed"
fi

# Start containers
echo ""
echo "Starting Docker Compose services..."
docker-compose up -d

# Wait for services to be healthy
echo ""
echo "Waiting for services to be healthy..."

# PostgreSQL
echo -n "Waiting for PostgreSQL... "
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U neondb_owner > /dev/null 2>&1; then
        echo "✓"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "TIMEOUT"
        exit 1
    fi
    echo -n "."
    sleep 2
done

# Kafka
echo -n "Waiting for Kafka... "
for i in {1..30}; do
    if docker-compose exec -T redpanda rpk cluster info > /dev/null 2>&1; then
        echo "✓"
        break
    fi
    if [ $i -eq 30 ]; then
        echo "TIMEOUT"
        exit 1
    fi
    echo -n "."
    sleep 2
done

# Dapr Placement
echo -n "Waiting for Dapr Placement... "
for i in {1..10}; do
    if docker-compose exec -T placement test -f /tmp/placement.ready > /dev/null 2>&1; then
        echo "✓"
        break
    fi
    if [ $i -eq 10 ]; then
        echo "✓ (assuming ready)"
    fi
    echo -n "."
    sleep 1
done

echo ""
echo "========================================"
echo "✓ Local Development Environment Ready!"
echo "========================================"
echo ""
echo "Services:"
echo "  - PostgreSQL: localhost:5432 (user: neondb_owner, password: password)"
echo "  - Kafka (Redpanda): localhost:19092"
echo "  - Dapr Placement: localhost:50005"
echo ""
echo "To initialize Kafka topics:"
echo "  docker-compose exec redpanda rpk topic list"
echo ""
echo "To view logs:"
echo "  docker-compose logs -f [service-name]"
echo ""
echo "To stop all services:"
echo "  docker-compose down"
echo ""
