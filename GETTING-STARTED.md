# Phase V - Getting Started Guide

## 🎯 Your Project is Ready to Run!

The entire development environment has been set up and is ready to go. Both the backend (FastAPI) and frontend (Next.js) are configured and have all dependencies installed.

---

## ⚡ Quick Start (3 Steps)

### Step 1: Start Docker Services (1 Terminal)

```bash
docker-compose up -d
```

This starts:
- PostgreSQL database (port 5432)
- Kafka/Redpanda (port 19092)
- Dapr service discovery (port 50005)

Wait 10-15 seconds for services to initialize.

### Step 2: Start Backend (2nd Terminal)

```bash
cd services/task-service
uvicorn src.main:app --reload --port 8000
```

Backend will be available at: **http://localhost:8000**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Step 3: Start Frontend (3rd Terminal)

```bash
cd frontend
npm run dev
```

Frontend will be available at: **http://localhost:3000**

---

## 🖱️ Automated Startup (Single Command)

### Windows Users
```batch
dev-startup.bat
```

### Linux/macOS/WSL Users
```bash
chmod +x dev-startup.sh
./dev-startup.sh
```

These scripts will automatically:
1. Start all Docker services
2. Install all dependencies
3. Launch both backend and frontend servers

---

## 📱 What You Get

### Frontend (http://localhost:3000)
- Task creation form
- Task list with filtering
- Responsive design
- Real-time notifications
- TypeScript type safety

### Backend API (http://localhost:8000)
- Complete REST API for tasks
- Dapr integration for events
- PostgreSQL persistence
- Swagger documentation
- Prometheus metrics

### Database (localhost:5432)
- PostgreSQL with 5 tables
- Migrations ready
- Sample data support

### Message Queue (localhost:19092)
- Kafka for event streaming
- Event publishing/subscribing
- 4 topic types: task-events, task-updates, reminders, audit-events

---

## 🧪 Run Tests

### Backend Tests
```bash
cd services/task-service
pytest                  # Run all 77 tests
pytest -m unit         # Only unit tests (fast)
pytest -m integration  # Only integration tests
```

### Frontend Tests
```bash
cd frontend
npm test               # Run Jest tests
npm run test:e2e       # Run E2E tests with Playwright
```

---

## 📚 Documentation

- **[PROJECT-STATUS.md](PROJECT-STATUS.md)** - Complete status and features
- **[DEV-SETUP.md](DEV-SETUP.md)** - Detailed setup guide
- **[FASTAPI-BASE-SETUP.md](FASTAPI-BASE-SETUP.md)** - Backend architecture
- **[services/task-service/STATE-MANAGEMENT.md](services/task-service/STATE-MANAGEMENT.md)** - Caching strategies

---

## 🔍 Service Overview

| Component | URL | Port | Status |
|-----------|-----|------|--------|
| Frontend | http://localhost:3000 | 3000 | ✅ Ready |
| Backend API | http://localhost:8000 | 8000 | ✅ Ready |
| API Docs | http://localhost:8000/docs | 8000 | ✅ Ready |
| PostgreSQL | localhost | 5432 | ✅ Ready |
| Kafka | localhost | 19092 | ✅ Ready |
| Dapr | localhost | 3500 | ✅ Ready |

---

## 🛠️ Development Tips

### Hot Reload
Both backend and frontend support hot reload:
- **Backend**: Changes to `.py` files auto-reload
- **Frontend**: Changes to `.tsx`/`.ts` files auto-reload

### Database Migrations
```bash
cd services/task-service

# Create a new migration
alembic revision --autogenerate -m "Add new column"

# Apply migrations
alembic upgrade head
```

### Code Formatting
```bash
# Backend
black src/

# Frontend
npm run format
```

### View Logs
```bash
# Docker services
docker-compose logs -f postgres

# Backend (in its terminal)
# Will show logs in the running terminal

# Frontend (in its terminal)
# Will show logs in the running terminal
```

---

## 🆘 Common Issues

### "Port already in use"
```bash
# Kill process on port (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Kill process on port (Linux/macOS)
lsof -i :8000
kill -9 <PID>
```

### "Docker daemon not running"
- Open Docker Desktop application
- Wait for it to fully start
- Try again

### "Database connection refused"
```bash
# Ensure services are running
docker-compose ps

# Check PostgreSQL
docker-compose logs postgres
```

### "npm module errors"
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

## 🎓 Project Structure

```
Phase V Advanced Cloud Deployment/
│
├── frontend/                        # Next.js Frontend
│   ├── src/
│   │   ├── pages/                  # Next.js pages
│   │   ├── components/             # React components
│   │   ├── hooks/                  # Custom React hooks
│   │   ├── context/                # Context providers
│   │   ├── api/                    # API client
│   │   └── types/                  # TypeScript types
│   ├── package.json
│   └── tsconfig.json
│
├── services/task-service/           # FastAPI Backend
│   ├── src/
│   │   ├── main.py                 # FastAPI app
│   │   ├── config.py               # Configuration
│   │   ├── database.py             # Database setup
│   │   ├── models/                 # SQLAlchemy models
│   │   ├── events/                 # Event serialization
│   │   ├── dapr/                   # Dapr integration
│   │   └── api/                    # API routes
│   ├── tests/                       # 77 tests
│   ├── requirements.txt
│   └── pytest.ini
│
├── services/shared/                 # Shared Code
│   ├── dapr_utils/                 # Dapr helpers
│   ├── models/                     # Shared models
│   └── schemas/                    # Shared schemas
│
├── docker-compose.yml               # Docker services config
├── dev-startup.bat                 # Windows startup script
├── dev-startup.sh                  # Unix startup script
├── DEV-SETUP.md                    # Setup guide
├── PROJECT-STATUS.md               # Project status
└── GETTING-STARTED.md              # This file
```

---

## 📖 Feature Highlights

### ✅ What's Implemented
- **Event-Driven**: Dapr Pub/Sub with Kafka
- **State Management**: React Query + Zustand + Context
- **Type Safety**: Full TypeScript coverage
- **Testing**: 77 comprehensive tests
- **Caching**: Smart cache strategies with recovery
- **Resilience**: Automatic fallback mechanisms
- **UI/UX**: Responsive React components with notifications

### 🔄 What's Next
- Task filters and search
- Reminders and recurring tasks
- Tag management
- User authentication
- Notification delivery
- Kubernetes deployment

---

## 💡 Pro Tips

1. **Use Swagger UI** (http://localhost:8000/docs) to test API endpoints interactively
2. **Check Docker logs** with `docker-compose logs -f` if services seem stuck
3. **Create `.env` files** in both frontend and backend with your environment variables
4. **Use VS Code** with:
   - Python extension (for backend debugging)
   - ES7+ React/Redux/React-Native snippets
   - Thunder Client or REST Client (for API testing)

---

## 🚀 You're Ready!

Everything is set up. Now you can:
1. Explore the UI at http://localhost:3000
2. Test the API at http://localhost:8000/docs
3. Run tests to verify everything works
4. Start building features!

**Have fun coding!** 🎉

---

## ❓ Need Help?

Refer to the documentation:
- Setup issues → Read [DEV-SETUP.md](DEV-SETUP.md)
- Project structure → Read [PROJECT-STATUS.md](PROJECT-STATUS.md)
- Backend details → Read [FASTAPI-BASE-SETUP.md](FASTAPI-BASE-SETUP.md)
- State management → Read [services/task-service/STATE-MANAGEMENT.md](services/task-service/STATE-MANAGEMENT.md)
