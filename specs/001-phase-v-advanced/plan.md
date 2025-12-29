# Implementation Plan: Phase V - Advanced Cloud Deployment

**Branch**: `001-phase-v-advanced` | **Date**: 2025-12-29 | **Spec**: [specs/001-phase-v-advanced/spec.md](spec.md)
**Input**: Feature specification from `/specs/001-phase-v-advanced/spec.md`

**Status**: Phase 1 Design (Data Model + API Contracts)

## Summary

Build an AI-powered, event-driven task management system with advanced features (recurring tasks, reminders, priorities, tags, audit logs) using microservices architecture. System decomposes into 4 services (Task, Notification, Audit, Conversation) communicating via Kafka events mediated by Dapr. Deploy to Kubernetes (Minikube locally, AKS/GKE/OKE in production) with PostgreSQL persistence and real-time client sync via WebSockets.

**Technical Approach**: Microservices + Event-Driven Architecture + Dapr Abstraction Layer + Kubernetes Orchestration

---

## Technical Context

**Language/Version**: Python 3.11+ (FastAPI backend), TypeScript/React (Next.js frontend)
**Primary Dependencies**: FastAPI, Next.js, Kafka (Redpanda/Strimzi), Dapr v1.0+, SQLAlchemy, Pydantic, asyncio
**Storage**: Neon PostgreSQL (Dapr-managed state + custom queries), Redis (optional caching via Dapr)
**Testing**: pytest (unit/integration), Playwright/Cypress (E2E), Docker Compose (local environment)
**Target Platform**: Linux/Kubernetes (Minikube locally, AKS/GKE/OKE in cloud)
**Project Type**: Web application with backend microservices
**Performance Goals**:
- Task creation: <30 seconds user time (p99)
- Task list load: <2 seconds for 100+ tasks (p95)
- Reminder delivery: <5 minutes from scheduled time (p95)
- Support 1,000 concurrent users without degradation
- 99% first-attempt reminder delivery rate

**Constraints**:
- Must use Dapr abstraction (no direct Kafka clients)
- No shared databases between services
- Event-driven only (no sync RPC for business logic)
- Kubernetes-native (all config via Helm, manifests)
- Backward-compatible event schemas

**Scale/Scope**:
- Phase V MVP: Single-user task management (future: team collaboration)
- 1,000-10,000 concurrent users
- ~5 microservices, ~50-100 database tables
- 4 Kafka topics (task-events, reminders, task-updates, audit-events)

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution Requirements (Principles I-VI)**:

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| **I. Spec-First** | Code implementation must reference Task IDs from tasks.md | ✅ PLANNED | Phase 2 (/sp.tasks) will create Task IDs; Phase 3 (/sp.implement) will reference them |
| **II. Microservice-First** | System decomposes into loosely-coupled services; each service owns database; no shared databases | ✅ PLANNED | 4 services designed below: Task Service, Notification Service, Audit Service, Conversation Service |
| **III. Event-Driven** | All inter-service communication via Kafka events (task-events, reminders, task-updates); no sync RPC | ✅ PLANNED | Event schemas and topics defined in Phase 1 design section |
| **IV. Dapr Mandatory** | All Kafka access via Dapr Pub/Sub; state via Dapr API; no direct client libraries | ✅ PLANNED | Dapr components configuration included in Phase 1 |
| **V. Kubernetes-Native** | All services run on K8s with Helm charts; Dapr sidecar injection; resource limits specified | ✅ PLANNED | Helm chart structure outlined; Dapr sidecar injection required |
| **VI. Tech Stack Non-Negotiable** | FastAPI, Next.js, Kafka, Dapr, PostgreSQL, GitHub Actions | ✅ PLANNED | All technologies selected and justified in Technical Context |

**Gate Result**: ✅ PASS - All constitution principles can be satisfied by this design. No violations or exceptions required.

---

## Service Decomposition

Following Constitution Principle II (Microservice-First Architecture), the system decomposes into 4 loosely-coupled services:

### 1. Task Service
**Responsibility**: Task CRUD operations, status management, recurring task patterns
**Owned Entities**: Task, RecurringPattern, TaskTag
**Events Published**: `task-events` (created, updated, completed, deleted)
**Events Consumed**: (none - Task Service is the source of truth)
**API**: REST endpoints for task operations
**Database**: PostgreSQL schema `tasks_schema`

### 2. Notification Service
**Responsibility**: Reminder scheduling, reminder delivery, notification state tracking
**Owned Entities**: Reminder, NotificationLog
**Events Published**: `task-updates` (reminder-acknowledged, reminder-failed)
**Events Consumed**: `task-events` (listens for task-created, task-updated)
**Database**: PostgreSQL schema `notifications_schema`
**Note**: Uses Dapr Jobs API for exact-time reminder execution (not polling)

### 3. Audit Service
**Responsibility**: Immutable event log, task history, compliance tracking
**Owned Entities**: TaskEvent, AuditLog
**Events Published**: (none - Audit Service records only)
**Events Consumed**: All topics (`task-events`, `reminders`, `task-updates`)
**Database**: PostgreSQL schema `audit_schema` (append-only)

### 4. Frontend (Next.js)
**Responsibility**: User interface, real-time task updates
**API Calls**: HTTP to Task Service (via Dapr Service Invocation)
**WebSocket**: Real-time sync via `task-updates` topic
**Dependencies**: Dapr Service Invocation

---

## Project Structure

### Documentation (this feature)

```text
specs/001-phase-v-advanced/
├── plan.md                          # This file (/sp.plan output)
├── research.md                      # Phase 0 output (PENDING)
├── data-model.md                    # Phase 1 output (PENDING)
├── quickstart.md                    # Phase 1 output (PENDING)
├── contracts/                       # Phase 1 output (PENDING)
│   ├── task-service-openapi.yaml
│   ├── notification-service-openapi.yaml
│   ├── audit-service-openapi.yaml
│   └── event-schemas.yaml
└── tasks.md                         # Phase 2 output (/sp.tasks - NOT created by /sp.plan)
```

### Source Code (Microservices Architecture)

```text
# Backend Microservices
services/
├── task-service/
│   ├── src/
│   │   ├── models/                  # Task, RecurringPattern, TaskTag
│   │   ├── api/                     # FastAPI routes: /tasks, /recurring
│   │   ├── services/                # TaskService, RecurringTaskService
│   │   ├── dapr/                    # Dapr Pub/Sub: publisher
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt

├── notification-service/
│   ├── src/
│   │   ├── models/                  # Reminder, NotificationLog
│   │   ├── services/                # ReminderService, NotificationService
│   │   ├── dapr/                    # Dapr Jobs, Pub/Sub consumer, State
│   │   ├── jobs/                    # Job handlers: handle_job_reminder
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt

├── audit-service/
│   ├── src/
│   │   ├── models/                  # TaskEvent, AuditLog
│   │   ├── api/                     # /audit/tasks/:id/history
│   │   ├── services/                # EventLogService
│   │   ├── dapr/                    # Dapr Pub/Sub consumer (all topics)
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt

└── shared/                          # Shared code
    ├── models/                      # Pydantic schemas, enums
    ├── dapr_utils/                  # Dapr client utilities
    └── constants/                   # Event names, statuses

# Frontend
frontend/
├── src/
│   ├── components/                  # TaskForm, TaskList, ReminderSettings
│   ├── pages/                       # /tasks, /reminders, /history
│   ├── services/                    # API clients, Dapr service invocation
│   ├── hooks/                       # useTask, useTasks, useReminders
│   ├── context/                     # TaskContext, AuthContext
│   └── types/                       # TypeScript types
├── tests/
├── next.config.js
└── package.json

# Infrastructure
k8s/
├── dapr/
│   ├── components-pubsub.yaml       # Kafka Pub/Sub
│   ├── components-state.yaml        # PostgreSQL state
│   ├── components-secrets.yaml      # Kubernetes Secrets
│   └── components-jobs.yaml         # Jobs API
├── helm/
│   ├── task-service-chart/
│   ├── notification-service-chart/
│   ├── audit-service-chart/
│   ├── frontend-chart/
│   └── values.yaml                  # Shared values
├── minikube/
│   ├── deploy.sh
│   └── cleanup.sh
└── monitoring/
    ├── prometheus-rules.yaml
    └── grafana/

# Local Development
docker-compose.yml                   # Kafka, PostgreSQL, Dapr
.env.example
config/logging.yaml

# CI/CD
.github/workflows/
├── build.yml
├── deploy-minikube.yml
├── deploy-gke.yml
└── integration-tests.yml
```

**Structure Decision**:
- **Architecture**: Microservices (4 services + 1 frontend)
- **Technology**: FastAPI (Python 3.11+), Next.js (React/TS)
- **Deployment**: Kubernetes + Helm charts
- **Local Dev**: Docker Compose
- **Rationale**: Aligns with Constitution Principles II-V (microservices, event-driven, Dapr, Kubernetes)

## Event Schema & Dapr Configuration

### Kafka Topics

**Task Events** (`task-events`)
- Published by: Task Service
- Consumed by: Notification Service, Audit Service
- Events: `task.created`, `task.updated`, `task.completed`, `task.deleted`

**Reminders** (`reminders`)
- Published by: Notification Service
- Consumed by: Audit Service, Frontend
- Events: `reminder.created`, `reminder.delivered`, `reminder.acknowledged`, `reminder.failed`

**Task Updates** (`task-updates`)
- Published by: Notification Service
- Consumed by: Frontend (WebSocket for real-time sync)
- Events: All reminder state changes

**Audit Events** (`audit-events`)
- Published by: All services (optional separate topic, or consumed from others)
- Consumed by: Audit Service (immutable log)

### Dapr Components (Kubernetes YAML)

1. **Pub/Sub (Kafka)**: kafka-pubsub component
2. **State (PostgreSQL)**: postgres-state component
3. **Secrets (K8s Secrets)**: kubernetes-secrets component
4. **Jobs (Dapr Built-in)**: dapr-jobs component for reminder scheduling

---

## No Complexity Violations

**Gate Result**: ✅ PASS
- Constitution fully satisfied
- All principles can be implemented without exception
- No simplification trade-offs required
