# Phase V: Advanced Cloud Deployment

Event-driven, microservices-based task management system with recurring tasks, reminders, priorities, tags, and audit logs.

**Status**: Phase 1 Setup (in progress)

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- kubectl & Minikube (for Kubernetes)

### Local Development Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd hackathon-05-Advanced-Cloud-Deployment

# 2. Start local infrastructure (Kafka, PostgreSQL, Dapr)
docker-compose up -d

# 3. Setup Python backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r services/task-service/requirements.txt

# 4. Setup Node frontend
cd frontend
npm install
npm run dev
```

## Project Structure

```
services/
  ├── task-service/          # Task CRUD, recurring patterns
  ├── notification-service/  # Reminders, scheduling
  ├── audit-service/         # Immutable event log
  └── shared/                # Shared utilities, models

frontend/                     # Next.js React application
k8s/                         # Kubernetes manifests, Helm charts
.github/workflows/           # CI/CD pipelines
config/                      # Logging, configuration
docker-compose.yml          # Local development environment
```

## Architecture

**Microservices**: 4 loosely-coupled services communicating via Kafka events (mediated by Dapr)

**Technology Stack**:
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Next.js (React/TypeScript)
- **Database**: Neon PostgreSQL
- **Message Queue**: Kafka
- **Abstraction**: Dapr (Pub/Sub, State, Jobs API)
- **Orchestration**: Kubernetes (Minikube locally)
- **IaC**: Helm charts

## Development Workflow

1. **Specification** (`specs/001-phase-v-advanced/spec.md`) - WHAT we're building
2. **Architecture** (`specs/001-phase-v-advanced/plan.md`) - HOW we're building it
3. **Tasks** (`specs/001-phase-v-advanced/tasks.md`) - Atomic implementation tasks
4. **Implementation** - Code with Task ID references

## Phases

- **Phase 1**: Setup (project structure, Docker, K8s, CI/CD)
- **Phase 2**: Foundation (databases, Dapr, API middleware, event infrastructure)
- **Phase 3**: User Story 1 - Task CRUD (MVP)
- **Phase 4**: User Story 2 - Tags/Filters
- **Phase 5**: User Story 3 - Reminders
- **Phase 6**: User Story 4 - Recurring Tasks
- **Phase 7**: User Story 5 - Audit Logs
- **Phase 8**: Polish & Observability

## Documentation

- [Specification](specs/001-phase-v-advanced/spec.md)
- [Architecture Plan](specs/001-phase-v-advanced/plan.md)
- [Data Model](specs/001-phase-v-advanced/data-model.md)
- [Implementation Tasks](specs/001-phase-v-advanced/tasks.md)

## License

Internal hackathon project - Anthropic Claude Code + SDD Workflow
