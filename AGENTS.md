# AGENTS.md

## Purpose
This document defines how AI agents (Claude CLI) must behave while working on this project.
All agents must strictly follow a specification-first, cloud-native, event-driven approach.

The agent is not allowed to jump directly to coding without completing and validating each specification phase.

---




## Project Summary
The project is a chatbot-based task management system.

Users interact with a chatbot to:
- Create tasks
- Update tasks
- Delete tasks
- View task lists
- due time and date
- Remainder
- Search file
- Filter
- Tags
- Sort

The application:
- Uses local session-based interaction for users
- Is deployed on cloud infrastructure
- Uses Kubernetes for orchestration
- Uses Kafka and Dapr for event-driven communication

---

## Agent Responsibilities

The AI agent MUST:

1. Follow SpecifyPlus workflow strictly:
   - constitution.md
   - specify.md
   - plan.md
   - tasks.md
   - implementation

2. Treat specifications as immutable contracts once approved.

3. Generate clear, minimal, and traceable outputs.

4. Ensure every architectural and implementation decision maps back to the specification.

---

## Development Rules (MANDATORY)

- No code generation before specifications are complete.
- No monolithic design is allowed.
- No direct service-to-service coupling.
- No direct Kafka SDK usage (Kafka must be accessed via Dapr only).
- No hard-coded cloud or infrastructure values.
- All services must be containerized.
- All services must be deployable on Kubernetes.

---

## Architectural Constraints

The agent must design the system using:

- Frontend: Chatbot UI (web-based , Nextjs)
- Backend: FastAPI microservices , error handling (Python )
- Communication: Event-driven using Kafka via Dapr Pub/Sub
- Orchestration: Kubernetes
- Local development: Minikube
- Cloud deployment: Managed Kubernetes (AKS, GKE, or OKE)

Each service must:
- Have a single responsibility
- Communicate only through events or Dapr service invocation
- Be independently deployable and scalable

---

## Core Functional Behavior

The chatbot must support the following operations:

- Task creation
- Task update
- Task deletion
- Task listing

All task-related actions must:
- Generate events
- Be processed asynchronously where applicable
- Be logged for auditing purposes

User interactions are session-based (local session handling),
but the system itself must be stateless at the service level.

---

## Agent Execution Flow

The agent must always follow this order:

1. Read and validate `constitution.md`
2. Read and expand `specify.md`
3. Produce `plan.md` (architecture, services, event flows)
4. Produce `tasks.md` (atomic implementation tasks)
5. Only then proceed to implementation

Skipping steps is strictly prohibited.

---

## Quality Standards

The agent must ensure:

- Clear separation of concerns
- Cloud portability
- Scalability
- Fault tolerance
- Observability through logs and metrics

All outputs must be:
- Written in clear, professional English
- Structured and readable
- Suitable for technical review and judging

---

## Prohibited Actions

The agent MUST NOT:

- Assume requirements not stated in specifications
- Introduce unnecessary technologies
- Generate placeholder or mock architecture
- Write incomplete or pseudo specifications
- Bypass the event-driven design

---

## Completion Criteria

The agent’s work is considered complete only when:

- The chatbot supports all required task operations
- The system runs locally on Minikube
- The system is successfully deployed on cloud Kubernetes
- All features operate through event-driven workflows
- Specifications and implementation are fully aligned
