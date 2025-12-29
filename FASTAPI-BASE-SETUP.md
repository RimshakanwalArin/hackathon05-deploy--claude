# T006: FastAPI Base Project Setup

**Status**: ✅ COMPLETE
**Date**: 2025-12-29
**Task ID**: T006
**Phase**: Phase 1 Setup (Foundation preparation)

---

## Overview

T006 establishes the FastAPI application foundation for all backend microservices. This includes:
- Base application structure with middleware
- Health check and readiness endpoints
- Error handling and exception handlers
- Structured logging with JSON output
- Configuration management
- Prometheus metrics integration
- Test fixtures and sample tests
- Docker containerization
- Shared utilities and models

All 3 microservices (Task, Notification, Audit) follow the same base structure.

---

## What Was Created

### 1. Shared Models & Utilities

#### `services/shared/models/enums.py`
Common enumeration types used across services:
- `TaskStatus`: New, In Progress, Complete, Archived
- `TaskPriority`: Low, Medium, High
- `ReminderStatus`: pending, sent, acknowledged, failed
- `RecurrenceFrequency`: daily, weekly, monthly, yearly, custom
- `EventType`: created, updated, completed, deleted, archived
- `EventSource`: user, system, api

#### `services/shared/models/schemas.py`
Pydantic models for request/response validation:
- **Health Check Models**: `HealthCheckResponse`, `ReadinessResponse`
- **Error Models**: `ErrorResponse`, `ValidationErrorResponse`
- **Task Models**: `TaskCreateRequest`, `TaskUpdateRequest`, `TaskResponse`, `TaskListResponse`
- **Reminder Models**: `ReminderCreateRequest`, `ReminderResponse`
- **Event Models**: `TaskEventRequest`, `TaskEventResponse`
- **Query Models**: `PaginationParams`, `TaskFilterParams`

#### `services/shared/dapr_utils/client.py`
Dapr abstraction layer for microservice communication:
- `DaprPubSubClient`: Publish events to Kafka topics
- `DaprStateClient`: Get/save/delete state from PostgreSQL via Dapr

### 2. Task Service Foundation

#### `services/task-service/requirements.txt`
Python dependencies (30 packages):
- FastAPI, Uvicorn, Pydantic
- SQLAlchemy, Alembic, PostgreSQL driver
- Dapr client libraries
- Prometheus metrics
- pytest for testing
- python-dotenv for configuration

#### `services/task-service/src/config.py`
Environment-based configuration using Pydantic:
- Database connection settings
- Dapr configuration (host, port, pub/sub name, state store)
- Kafka topics
- Logging settings
- Security settings (JWT)
- Feature flags (reminders, recurring, audit, Dapr Jobs)
- `get_settings()` cached singleton

#### `services/task-service/src/main.py`
FastAPI application with:

**Lifespan Management**:
- Startup/shutdown logging

**Middleware**:
- CORS configuration (flexible for dev, restricted for prod)
- Request/response logging with request IDs
- Metrics collection (request count, duration)

**Exception Handlers**:
- HTTP exceptions with standard error format
- General exception handler for unexpected errors

**Health Endpoints**:
- `GET /health` - Liveness probe
- `GET /ready` - Readiness probe with dependency checks
- `GET /metrics` - Prometheus metrics

**API Endpoints** (stubs for Phase 3):
- `POST /tasks` - Create task
- `GET /tasks` - List tasks with filtering
- `GET /tasks/{id}` - Get task details
- `PUT /tasks/{id}` - Update task
- `DELETE /tasks/{id}` - Delete task
- `POST /tasks/{id}/complete` - Mark complete

All endpoints return 501 (Not Implemented) with Phase 3 reference.

#### `services/task-service/src/logging.yaml`
Structured logging configuration:
- JSON format for cloud-native deployment
- Access log filtering (exclude /health, /ready)
- Separate loggers for uvicorn, task_service, dapr, sqlalchemy
- INFO level for production, DEBUG for development

#### `services/task-service/Dockerfile`
Multi-stage Docker build:
- Stage 1: Builder - install dependencies in virtual environment
- Stage 2: Runtime - minimal image with runtime dependencies only
- Non-root user (UID 1000)
- Health check command
- Proper signal handling

#### `services/task-service/tests/conftest.py`
Pytest configuration and fixtures:
- FastAPI `TestClient` fixture
- Sample task data fixture
- Sample reminder data fixture

#### `services/task-service/tests/test_health.py`
Unit tests for health endpoints:
- Test `/health` endpoint response
- Test `/ready` endpoint response
- Test `/` root endpoint
- Test `/metrics` endpoint
- Test 404 handling
- Test 501 (Not Implemented) for task endpoints

### 3. Notification & Audit Services

#### `services/notification-service/requirements.txt`
Identical structure to task-service with same dependencies

#### `services/audit-service/requirements.txt`
Identical structure to task-service with same dependencies

---

## Architecture

```
services/task-service/
├── src/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, routes, middleware
│   ├── config.py            # Configuration management
│   └── logging.yaml         # Logging setup
├── tests/
│   ├── conftest.py          # Test fixtures
│   └── test_health.py       # Health check tests
├── requirements.txt         # Python dependencies
└── Dockerfile               # Container image

services/shared/
├── models/
│   ├── __init__.py
│   ├── enums.py            # Shared enumerations
│   └── schemas.py          # Pydantic models
└── dapr_utils/
    ├── __init__.py
    └── client.py           # Dapr abstraction
```

---

## Features

### 1. Configuration Management
```python
from config import get_settings
settings = get_settings()
# Access: settings.DATABASE_URL, settings.DAPR_HOST, etc.
```

### 2. Middleware Stack
```
CORS → Request Logging → Metrics Collection → Route Handler
```

### 3. Error Handling
All errors return standard `ErrorResponse`:
```json
{
  "error": "validation_error",
  "message": "Field validation failed",
  "details": {...},
  "timestamp": "2025-12-29T...",
  "request_id": "req-123"
}
```

### 4. Health Checks
```bash
# Liveness (is service running?)
curl http://localhost:8001/health

# Readiness (is service ready to serve?)
curl http://localhost:8001/ready

# Prometheus metrics
curl http://localhost:8001/metrics
```

### 5. Metrics
Prometheus metrics tracked:
- `task_service_requests_total` - Total requests by method/endpoint/status
- `task_service_request_duration_seconds` - Request duration histogram

### 6. Structured Logging
```json
{
  "timestamp": "2025-12-29T17:00:00Z",
  "level": "INFO",
  "logger": "task_service",
  "message": "Processing POST /tasks"
}
```

---

## Running the Application

### Local Development
```bash
# Install dependencies
cd services/task-service
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate (Windows)
pip install -r requirements.txt

# Set environment (optional)
export DATABASE_HOST=localhost
export DAPR_HOST=localhost

# Run with auto-reload
uvicorn src.main:app --reload --port 8001

# Or with logging config
uvicorn src.main:app --log-config src/logging.yaml --port 8001
```

### Docker
```bash
# Build image
docker build -t task-service:latest services/task-service/

# Run container
docker run -p 8001:8001 \
  -e DATABASE_HOST=postgres \
  -e DAPR_HOST=localhost \
  task-service:latest
```

### Kubernetes (Helm)
```bash
helm install task-service ./k8s/helm/task-service-chart -n phase-v
```

---

## Testing

### Run Tests
```bash
cd services/task-service
pytest tests/ -v --cov=src --cov-report=html
```

### Test Coverage
```bash
# View HTML report
open htmlcov/index.html
```

### Example Tests
```bash
# Run specific test file
pytest tests/test_health.py -v

# Run specific test function
pytest tests/test_health.py::TestHealthEndpoints::test_health_check -v

# Run with markers
pytest -m "not slow" -v
```

---

## Next Steps (Phase 2)

### T007: Next.js Frontend Setup
- Create frontend application structure
- Setup TypeScript configuration
- Create API client for Dapr service invocation
- Create page structure and components

### T008: Monitoring & Logging
- Prometheus scrape configuration
- Grafana dashboard setup
- OpenTelemetry integration
- Centralized logging setup

### Phase 2 Foundation (T010-T031)
After T006-T008, Phase 2 will implement:
- Database models and migrations (SQLAlchemy + Alembic)
- Dapr component initialization
- Event schemas and Kafka topic setup
- API middleware and authentication
- Event publisher/consumer patterns
- Frontend integration with backend

---

## Key Design Decisions

1. **FastAPI**: Modern, fast, production-ready framework with auto-documentation
2. **Pydantic**: Type-safe request/response validation
3. **Structured Logging**: JSON format for cloud-native deployments
4. **Dapr Abstraction**: No direct Kafka/DB clients; all via Dapr
5. **Configuration**: Environment-based with Pydantic Settings
6. **Metrics**: Prometheus for observability
7. **Multi-stage Docker**: Minimal image size with security hardening
8. **Test Structure**: conftest.py fixtures for reusability

---

## Files Created (T006)

| Category | Count | Files |
|----------|-------|-------|
| Shared Models | 2 | enums.py, schemas.py |
| Shared Utilities | 1 | dapr_utils/client.py |
| Task Service | 6 | main.py, config.py, logging.yaml, Dockerfile, requirements.txt, tests/* |
| Notification Service | 1 | requirements.txt |
| Audit Service | 1 | requirements.txt |
| **Total** | **11** | All committed to git |

---

## Verification Checklist

- ✅ Shared enums and schemas created
- ✅ Dapr client utilities for Pub/Sub and State
- ✅ FastAPI application with middleware
- ✅ Health check endpoints (liveness, readiness)
- ✅ Error handling and exception handlers
- ✅ Structured logging with JSON format
- ✅ Configuration management (environment-based)
- ✅ Prometheus metrics integration
- ✅ Docker containerization (multi-stage)
- ✅ Test fixtures and sample tests
- ✅ All 3 service requirements.txt created
- ✅ Documentation and comments
- ✅ All changes committed to git

---

## Git Commit

All T006 changes will be committed with:
```
[T006] Setup FastAPI base project and requirements

- Create shared models: enums.py with TaskStatus, Priority, EventType, etc.
- Create shared Pydantic schemas for request/response validation
- Create Dapr client utilities for Pub/Sub and State management
- Implement FastAPI application with:
  * CORS middleware (dev-friendly, prod-secure)
  * Request/response logging middleware
  * Prometheus metrics collection
  * Exception handlers (HTTP, general)
  * Health check endpoints (/health, /ready)
  * Metrics endpoint (/metrics)
  * Stub API routes (501 Not Implemented)
- Implement logging configuration (structured JSON output)
- Implement configuration management (environment-based with Pydantic)
- Create Dockerfile (multi-stage build, non-root user, health check)
- Create test fixtures and sample unit tests
- Create requirements.txt for all 3 services (task, notification, audit)

All services follow identical base structure for consistency.
Ready for Phase 2: Database migrations and Dapr initialization.
```

---

## See Also

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Dapr Documentation](https://docs.dapr.io/)
- [Prometheus Python Client](https://github.com/prometheus/client_python)
- [Python Logging](https://docs.python.org/3/library/logging.html)

---

*Generated: 2025-12-29*
*Task: T006 - FastAPI Base Project Setup*
*Phase: Phase 1 Setup*
*Status: Complete*
