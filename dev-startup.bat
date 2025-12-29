@echo off
REM Phase V Advanced Cloud Deployment - Development Startup Script
REM Windows batch script to run Docker services + Backend + Frontend

echo.
echo ========================================
echo Phase V Development Environment Startup
echo ========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not installed or not in PATH
    echo Please install Docker Desktop from https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Start Docker compose services
echo [1/3] Starting Docker services (PostgreSQL, Kafka, Dapr)...
cd /d "%~dp0"
docker-compose up -d

if errorlevel 1 (
    echo ERROR: Failed to start Docker services
    pause
    exit /b 1
)

REM Wait for services to be healthy
echo Waiting for services to be healthy...
timeout /t 10 /nobreak

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Install Python dependencies
echo.
echo [2/3] Installing backend dependencies...
cd /d "%~dp0services\task-service"
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    pause
    exit /b 1
)

REM Start backend server in a new window
echo.
echo [3/3] Starting backend and frontend servers...
echo.
echo Starting Backend (FastAPI on http://localhost:8000)...
start "Backend - FastAPI" cmd /k "cd /d "%~dp0services\task-service" && uvicorn src.main:app --reload --port 8000"

REM Wait a moment for backend to start
timeout /t 3 /nobreak

REM Start frontend server in a new window
echo Starting Frontend (Next.js on http://localhost:3000)...
start "Frontend - Next.js" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo ========================================
echo Development Environment Started!
echo ========================================
echo.
echo Services:
echo   - Backend API:     http://localhost:8000
echo   - Frontend:        http://localhost:3000
echo   - PostgreSQL:      localhost:5432
echo   - Kafka/Redpanda:  localhost:19092
echo   - Dapr:            localhost:3500
echo.
echo Docker Containers:
docker ps --filter "label!=null" --format "table {{.Names}}\t{{.Status}}"
echo.
echo To stop all services, close the terminal windows and run:
echo   docker-compose down
echo.
pause
