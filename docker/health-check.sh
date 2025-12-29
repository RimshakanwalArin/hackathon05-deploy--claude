#!/bin/bash

# Phase V Advanced Cloud Deployment
# Docker Compose Health Check Script

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "========================================"
echo "Phase V Advanced Cloud Deployment"
echo "Health Check"
echo "========================================"
echo ""

HEALTH_OK=0
HEALTH_FAIL=0

# Check PostgreSQL
echo -n "PostgreSQL... "
if docker-compose exec -T postgres pg_isready -U neondb_owner > /dev/null 2>&1; then
    echo "✓"
    ((HEALTH_OK++))
else
    echo "✗ (not responding)"
    ((HEALTH_FAIL++))
fi

# Check Kafka
echo -n "Kafka (Redpanda)... "
if docker-compose exec -T redpanda rpk cluster info > /dev/null 2>&1; then
    echo "✓"
    ((HEALTH_OK++))
else
    echo "✗ (not responding)"
    ((HEALTH_FAIL++))
fi

# Check Dapr Placement
echo -n "Dapr Placement... "
if docker-compose ps placement | grep "Up" > /dev/null 2>&1; then
    echo "✓"
    ((HEALTH_OK++))
else
    echo "✗ (not running)"
    ((HEALTH_FAIL++))
fi

# List containers
echo ""
echo "Running Containers:"
docker-compose ps

# Kafka Topics
echo ""
echo "Kafka Topics:"
docker-compose exec -T redpanda rpk topic list 2>/dev/null || echo "  (Kafka not ready)"

echo ""
echo "========================================"
echo "Health Check Summary: $HEALTH_OK OK, $HEALTH_FAIL Failed"
echo "========================================"

if [ $HEALTH_FAIL -gt 0 ]; then
    exit 1
fi
