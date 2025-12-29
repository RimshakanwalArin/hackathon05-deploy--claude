# Phase V Development Setup Guide

Complete guide to running the entire development environment locally.

## 📋 Prerequisites

### Required Software
- **Docker Desktop** (v4.0+) - [Download](https://www.docker.com/products/docker-desktop)
- **Python** (v3.11+) - [Download](https://www.python.org/downloads/)
- **Node.js** (v18+) - [Download](https://nodejs.org/)
- **npm** (v9+) - Usually installed with Node.js

### System Requirements
- **Disk Space**: 5GB (for Docker images and dependencies)
- **RAM**: 4GB minimum (8GB+ recommended)
- **CPU**: Multi-core recommended
- **Ports Required**: 3000, 5432, 8000, 8001, 8002, 8003, 3500, 19092

## 🚀 Quick Start (Automated)

### Windows
```batch
# Run the batch script
dev-startup.bat
```

### Linux / macOS / WSL
```bash
# Make script executable
chmod +x dev-startup.sh

# Run the script
./dev-startup.sh
```

These scripts will:
1. Start Docker services (PostgreSQL, Kafka, Dapr)
2. Install backend Python dependencies
3. Install frontend npm dependencies
4. Start the backend server
5. Start the frontend server

## 🔧 Manual Setup

If you prefer to run things manually or the scripts don't work:

### Step 1: Start Docker Services

```bash
docker-compose up -d
```

Wait for services to be healthy:
```bash
# Check container status
docker-compose ps

# Watch logs
docker-compose logs -f
```

Expected output:
- ✅ postgres (listening on :5432)
- ✅ redpanda/kafka (listening on :19092)
- ✅ placement (Dapr service on :50005)

### Step 2: Set Up Backend

```bash
# Navigate to task-service
cd services/task-service

# Install Python dependencies
pip install -r requirements.txt

# Start FastAPI server (port 8000)
uvicorn src.main:app --reload --port 8000
```

Backend will be available at: **http://localhost:8000**

API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Step 3: Set Up Frontend

In a new terminal:

```bash
# Navigate to frontend
cd frontend

# Install npm dependencies (if not already done)
npm install

# Start Next.js dev server (port 3000)
npm run dev
```

Frontend will be available at: **http://localhost:3000**

## 📍 Service Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:3000 | Next.js UI |
| Backend API | http://localhost:8000 | FastAPI Server |
| API Docs | http://localhost:8000/docs | Swagger UI |
| PostgreSQL | localhost:5432 | Database |
| Kafka | localhost:19092 | Message Broker |
| Dapr HTTP | localhost:3500 | Dapr Service Invocation |

## Database Connection

### Using PostgreSQL CLI

```bash
# Connect to database
psql -h localhost -U neondb_owner -d neondb

# Password: password
```

### Connection String

```
postgresql://neondb_owner:password@localhost:5432/neondb
```

### PgAdmin (Optional)

Add a PgAdmin container to docker-compose.yml:

```yaml
pgadmin:
  image: dpage/pgadmin4:latest
  environment:
    PGADMIN_DEFAULT_EMAIL: admin@example.com
    PGADMIN_DEFAULT_PASSWORD: admin
  ports:
    - "5050:80"
  networks:
    - phase-v-network
```

Then access at: http://localhost:5050

## 🔌 Environment Variables

### Backend (services/task-service)

Create `.env` file in `services/task-service`:

```env
# Database
DATABASE_URL=postgresql://neondb_owner:password@localhost:5432/neondb

# Kafka/Redpanda
KAFKA_BROKERS=localhost:19092

# Dapr
DAPR_HOST=localhost
DAPR_HTTP_PORT=3500

# Service Configuration
SERVICE_NAME=task-service
LOG_LEVEL=debug
```

### Frontend (frontend)

Create `.env.local` file in `frontend`:

```env
NEXT_PUBLIC_API_URL=http://localhost:3000
NEXT_PUBLIC_TASK_SERVICE_URL=http://localhost:8001
NEXT_PUBLIC_DAPR_HTTP_PORT=3500
```

## 📦 Project Structure

```
.
├── services/
│   ├── task-service/         # Main backend service
│   │   ├── src/main.py       # FastAPI app
│   │   ├── requirements.txt  # Python dependencies
│   │   └── ...
│   ├── shared/               # Shared utilities
│   │   ├── dapr_utils/       # Dapr helpers
│   │   └── ...
├── frontend/                 # Next.js frontend
│   ├── src/
│   │   ├── pages/           # Next.js pages
│   │   ├── components/      # React components
│   │   ├── hooks/           # Custom hooks
│   │   ├── context/         # Context providers
│   │   ├── api/             # API client
│   │   └── types/           # TypeScript types
│   ├── package.json
│   └── tsconfig.json
├── docker-compose.yml        # Docker services
├── dev-startup.bat          # Windows startup script
├── dev-startup.sh           # Unix startup script
└── ...
```

## ⚙️ Common Commands

### Docker Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Restart a specific service
docker-compose restart postgres

# Remove volumes (WARNING: deletes data!)
docker-compose down -v
```

### Backend Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run server with auto-reload
uvicorn src.main:app --reload --port 8000

# Run tests
pytest

# Run specific test file
pytest tests/test_events.py

# Run with coverage
pytest --cov=src

# Format code
black src

# Lint code
flake8 src
```

### Frontend Development

```bash
# Install dependencies
npm install

# Run dev server
npm run dev

# Build for production
npm run build

# Start production build
npm start

# Run linter
npm run lint

# Run tests
npm test

# Format code
npm run format
```

## 🔍 Debugging

### Backend Debugging (Python)

Add breakpoints in VS Code:
```python
import pdb; pdb.set_trace()  # Python debugger
```

Or use Python extension for VS Code with debugger configuration.

### Frontend Debugging (TypeScript/React)

Use browser DevTools:
- Press `F12` in browser
- Check Console, Network, React DevTools

### Docker Debugging

```bash
# View service logs
docker-compose logs -f <service-name>

# Execute command in container
docker-compose exec postgres psql -U neondb_owner -d neondb

# Inspect container
docker inspect phase-v-postgres
```

## 🧪 Testing

### Backend Tests

```bash
cd services/task-service

# Run all tests
pytest

# Run specific test category
pytest -m unit
pytest -m integration

# Run tests with coverage
pytest --cov=src --cov-report=html
```

### Frontend Tests

```bash
cd frontend

# Run Jest tests
npm test

# Run with coverage
npm test -- --coverage

# Run E2E tests
npm run test:e2e
```

## 🚨 Troubleshooting

### Port Already in Use

```bash
# Find process using port
# Windows
netstat -ano | findstr :8000

# Linux/macOS
lsof -i :8000

# Kill process (Windows)
taskkill /PID <PID> /F

# Kill process (Linux/macOS)
kill -9 <PID>
```

### Docker Service Won't Start

```bash
# Clean up Docker
docker-compose down -v
docker system prune -a

# Restart Docker daemon
# Windows: Restart Docker Desktop
# Linux: sudo systemctl restart docker

# Try again
docker-compose up -d
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check if port 5432 is listening
# Windows: netstat -ano | findstr 5432
# Linux: ss -tlnp | grep 5432

# Try connecting with psql
psql -h localhost -U neondb_owner -d neondb
```

### npm/pip Dependency Issues

```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install

# Clear pip cache
pip cache purge
rm -rf venv
pip install -r requirements.txt
```

## 📚 Documentation

- [Backend Setup](services/task-service/README.md)
- [Frontend Setup](frontend/README.md)
- [API Documentation](http://localhost:8000/docs)
- [Dapr Documentation](https://docs.dapr.io/)
- [Next.js Documentation](https://nextjs.org/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## 🔐 Security Notes

⚠️ **Development Only** - These credentials are for local development only:

```
PostgreSQL User: neondb_owner
PostgreSQL Password: password
PgAdmin Email: admin@example.com
PgAdmin Password: admin
```

Never use these in production! Use strong passwords and secure key management.

## 💡 Tips

1. **Hot Reload**: Both backend and frontend support hot reload during development
2. **Database Migrations**: Run Alembic migrations in backend container if needed
3. **Logs**: Check Docker logs for service errors: `docker-compose logs -f`
4. **Performance**: Run tests separately from dev server to avoid conflicts
5. **Formatting**: Use formatters (Black for Python, Prettier for TypeScript)

## 🆘 Getting Help

If you encounter issues:

1. Check the troubleshooting section above
2. Review Docker logs: `docker-compose logs`
3. Check backend logs in terminal
4. Check browser console for frontend errors
5. Verify all prerequisites are installed
6. Ensure ports are not in use by other services

## 📝 Next Steps

After setup, you can:

1. Run the test suite
2. Explore the API with Swagger UI
3. Test the frontend application
4. Start building new features
5. Review the project specification

Happy coding! 🚀
