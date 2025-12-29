#!/bin/bash

# Phase V Advanced Cloud Deployment - Development Startup Script
# Bash script to run Docker services + Backend + Frontend

set -e

echo ""
echo "========================================"
echo "Phase V Development Environment Startup"
echo "========================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "ERROR: Docker is not installed"
    echo "Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python 3.11+ from https://www.python.org/downloads/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Start Docker compose services
echo "[1/3] Starting Docker services (PostgreSQL, Kafka, Dapr)..."
docker-compose up -d

# Wait for services to be healthy
echo "Waiting for services to be healthy..."
sleep 10

# Install Python dependencies
echo ""
echo "[2/3] Installing backend dependencies..."
cd services/task-service
pip install -r requirements.txt
cd ../..

# Start servers
echo ""
echo "[3/3] Starting backend and frontend servers..."
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    docker-compose down
}

trap cleanup EXIT INT TERM

# Start backend in background
echo "Starting Backend (FastAPI on http://localhost:8000)..."
cd services/task-service
uvicorn src.main:app --reload --port 8000 &
BACKEND_PID=$!
cd ../..

# Wait a moment for backend to start
sleep 3

# Start frontend in background
echo "Starting Frontend (Next.js on http://localhost:3000)..."
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "========================================"
echo "Development Environment Started!"
echo "========================================"
echo ""
echo "Services:"
echo "  - Backend API:     http://localhost:8000"
echo "  - Frontend:        http://localhost:3000"
echo "  - PostgreSQL:      localhost:5432"
echo "  - Kafka/Redpanda:  localhost:19092"
echo "  - Dapr:            localhost:3500"
echo ""
echo "Docker Containers:"
docker ps --filter "label!=null" --format "table {{.Names}}\t{{.Status}}"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for both processes
wait
