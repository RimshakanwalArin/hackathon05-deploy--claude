# TaskFlow Phase V Constitution

<!--
  SYNC IMPACT REPORT
  ==================
  Version: 0.1.0 → 1.0.0 (MAJOR: Initial constitution ratification)
  New Principles: I-VI (all)
  New Sections: Mandatory Technologies, Architectural Principles, Development Workflow
  Templates Updated: ✅ (plan, spec, tasks templates will reference this)
  Follow-up: None - all placeholders resolved
-->

## Core Principles

### I. Specification-First Development (NON-NEGOTIABLE)

All implementation MUST be preceded by written specification. No code is written without:
- A completed `spec.md` detailing WHAT the feature does (requirements, journeys, acceptance criteria)
- An approved `plan.md` detailing HOW it will be built (architecture, components, interfaces)
- Breakdown into atomic tasks in `tasks.md` with explicit Task IDs
- Every code change MUST reference at least one Task ID

**Rationale**: Prevents vague requirements, ensures alignment, and guarantees traceability from code back to specification.

### II. Microservice-First Architecture

The system MUST be decomposed into loosely-coupled microservices:
- Each service owns its own database (no shared databases between services)
- Services communicate exclusively via events (Kafka) mediated by Dapr
- No direct HTTP calls between services for business logic (only for discovery/health)
- Service contracts are immutable; changes require new service versions or event schema migrations

**Rationale**: Enables independent scaling, deployment, and failure isolation. Event-driven loosely coupled systems are more resilient and testable in isolation.

### III. Event-Driven Communication (NON-NEGOTIABLE)

All inter-service communication MUST flow through Kafka events via Dapr Pub/Sub:
- Task CRUD operations publish `task-events` (created, updated, completed, deleted)
- Due date/reminder logic publishes `reminders` events
- State changes publish `task-updates` events for real-time client sync
- No synchronous RPC between services for business operations
- Event schemas are versioned and backward-compatible

**Rationale**: Decouples temporal dependencies, enables auditing, supports async processing for reminders and recurring tasks, scales horizontally.

### IV. Dapr Abstraction Mandatory

All distributed application concerns MUST use Dapr abstractions:
- **Pub/Sub**: Kafka access only via Dapr (no direct Kafka client code)
- **State Management**: Conversation history and conversation state stored via Dapr state API
- **Service Invocation**: Frontend→Backend communication via Dapr sidecar (automatic retries, mTLS)
- **Secrets Management**: API keys, DB credentials accessed via Dapr secrets API
- **Bindings (future)**: Scheduled jobs via Dapr Jobs API (not cron polling)

**Rationale**: Vendor independence; swap Kafka for RabbitMQ with YAML config change, not code refactor. Portable across Minikube/AKS/GKE/OKE without code changes.

### V. Kubernetes-Native Deployment

All services MUST run on Kubernetes with explicit container and orchestration definitions:
- Local: Minikube (single-node, ephemeral Kafka/databases acceptable for dev)
- Cloud: Azure AKS, Google Cloud GKE, or Oracle OKE
- All configuration via Helm charts (no manual kubectl apply for services)
- Dapr sidecar injection required on all pods
- Resource requests/limits must be specified for every container

**Rationale**: Production-grade infrastructure from day one; consistent local/cloud parity; enables scaling and observability.

### VI. Technology Stack is Non-Negotiable

The following stack is mandatory and must not be substituted:
- **Backend**: FastAPI (Python) for all services
- **Frontend**: Next.js (React/TypeScript)
- **Event Stream**: Kafka (via Redpanda Cloud or Strimzi self-hosted)
- **Distributed Runtime**: Dapr v1.0+
- **Orchestration**: Kubernetes (Minikube locally, AKS/GKE/OKE in cloud)
- **Database**: Neon (PostgreSQL) for persistent state
- **State Storage**: PostgreSQL via Dapr state management

Exceptions require written amendment to this constitution and architectural decision record (ADR).

## Mandatory Technologies

### Required Stack
- **Backend Services**: FastAPI (async, Python 3.10+)
- **Frontend**: Next.js with TypeScript
- **Event Streaming**: Kafka (Redpanda Cloud preferred for cloud, Strimzi for self-hosted K8s)
- **Distributed Runtime**: Dapr (v1.0+) for Pub/Sub, State, Service Invocation, Secrets
- **Orchestration**: Kubernetes (Minikube for local, AKS/GKE/OKE for cloud)
- **Database**: Neon PostgreSQL
- **CI/CD**: GitHub Actions

### Prohibited Substitutions
- No REST for inter-service communication (events only)
- No direct database access across service boundaries
- No monolithic architecture
- No hardcoded connection strings or secrets in code
- No polling-based job scheduling (use Dapr Jobs API)

## Architectural Principles

### Loose Coupling
- Services are unaware of other services' internal structure
- Communication is async via events, not sync RPC
- Event contracts are versioned independently
- A failed service does not cascade failures to consumers (bounded contexts)

### High Cohesion
- Each service has a single, well-defined responsibility
- Code within a service is organized by feature, not by technical layer
- Shared utilities are extracted only when used in 3+ services

### Event-Driven Workflows
- Task CRUD operations are events, not RPC
- Reminders are scheduled via Dapr Jobs API (exact time) or Dapr Bindings (cron)
- Recurring tasks are spawned via async job processors listening to events
- Audit trail is automatic (event log is the source of truth)

### Database per Service
- Todo Service owns `tasks`, `task_history` tables
- Notification Service owns `reminders`, `notification_log` tables
- Conversation Service owns `conversations`, `messages` tables
- Services read-only access to other schemas is forbidden (use events)

## Development Workflow

### Specification Phase
1. User story or feature request arrives
2. `/sp.specify` captures WHAT in narrative + acceptance criteria
3. User approves specification (no ambiguity allowed)
4. Specification versioned in `specs/<feature>/spec.md`

### Planning Phase
1. `/sp.plan` generates HOW: component breakdown, APIs, event schemas, service boundaries
2. Architecture Decision Records (ADRs) created for significant decisions
3. Plan versioned in `specs/<feature>/plan.md`
4. Plan approval gates: tech lead/architect sign-off required

### Task Breakdown Phase
1. `/sp.tasks` atomizes plan into Task IDs (T-001, T-002, etc.)
2. Each task includes: preconditions, expected outputs, code files to modify
3. Tasks linked back to spec and plan sections
4. Tasks versioned in `specs/<feature>/tasks.md`

### Implementation Phase
1. Developer selects task from `specs/<feature>/tasks.md`
2. Code written with Task ID referenced in comments (e.g., `// [Task T-001]`)
3. Tests written before or alongside code (TDD preferred)
4. PR references Task ID; PR review verifies spec compliance
5. PHR (Prompt History Record) created post-implementation linking code→task→spec

### Quality Gates
- All tests pass (unit + integration)
- All acceptance criteria from spec are met
- Code references Task IDs
- No code is merged without specification trace
- Schema/API changes approved via ADR (if significant)

## Governance

### Constitution as Source of Truth
This constitution supersedes all other guidance documents, coding standards, and informal agreements. Any conflict between this constitution and other rules is resolved in favor of the constitution.

### Amendment Procedure
1. Proposed amendment includes: rationale, impact on existing tasks, migration path
2. Amendments are versioned following semantic versioning:
   - **MAJOR**: Principle removed, redefined, or architectural breaking change
   - **MINOR**: New principle added, existing principle expanded materially
   - **PATCH**: Clarifications, wording fixes, non-semantic refinements
3. All PRs must verify compliance with current constitution version
4. Ratification requires team consensus before merge

### Compliance Review
- Every PR title must include `[Task T-XXX]` referencing a task in the current feature's `tasks.md`
- Code review MUST verify that task preconditions are met and outputs are complete
- Schema or API changes trigger ADR creation (Architectural Decision Record)
- Dapr usage is audited: no direct Kafka, Redis, or database client libraries in service code

### Deviations and Exceptions
Exceptions to this constitution require:
1. Written justification document (e.g., security vulnerability discovery)
2. Temporary exception with explicit sunset date
3. ADR entry documenting the exception and planned remediation
4. All exceptions expire within one sprint; renewal requires re-justification

**Version**: 1.0.0 | **Ratified**: 2025-12-29 | **Last Amended**: 2025-12-29
