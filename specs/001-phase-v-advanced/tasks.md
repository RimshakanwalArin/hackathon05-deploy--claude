# Tasks: Phase V - Advanced Cloud Deployment

**Feature**: Phase V - Advanced Cloud Deployment (Task Management with Recurring Tasks, Reminders, Tags, Audit)
**Branch**: `001-phase-v-advanced`
**Date**: 2025-12-29

**Input**: Design documents from `/specs/001-phase-v-advanced/`
- spec.md: 5 user stories (P1-P3) with acceptance scenarios
- plan.md: Microservices architecture (4 services), event-driven (Kafka/Dapr), Kubernetes deployment
- data-model.md: 6 entities with schema definitions

**Organization**: Tasks grouped by user story (P1, P2, P3) to enable independent implementation and testing. Each story is independently testable and deployable.

**MVP Scope**: User Story 1 (Task CRUD) can ship as complete feature

---

## Format: `[ID] [P?] [Story] Description`

- **Checkbox**: `- [ ]` marks incomplete tasks
- **ID**: Sequential task number (T001, T002, etc.)
- **[P]**: Can run in parallel (different files, no blocking dependencies)
- **[Story]**: User story label (US1, US2, US3, US4, US5) - only in story phases, not Setup/Foundational/Polish
- **Description**: Action + exact file path

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Initialize project structure, dependencies, Docker, Git

- [ ] T001 Create project directory structure per plan.md (services/, frontend/, k8s/, docker-compose.yml, .github/workflows/)
- [ ] T002 [P] Initialize backend services: create services/{task-service,notification-service,audit-service,shared}/src/, tests/, Dockerfile, requirements.txt
- [ ] T003 [P] Initialize frontend: create frontend/src/{components,pages,services,hooks,context,types}, frontend/tests/, next.config.js, package.json
- [ ] T004 [P] Create Docker Compose stack: docker-compose.yml with Kafka, PostgreSQL, Dapr sidecars, Redis (optional)
- [ ] T005 Create Kubernetes infrastructure: k8s/{dapr,helm,minikube,monitoring}/ directories with placeholder files
- [ ] T006 [P] Initialize CI/CD: create .github/workflows/{build.yml, deploy-minikube.yml, deploy-gke.yml, integration-tests.yml}
- [ ] T007 [P] Create configuration files: .env.example, config/logging.yaml, k8s/dapr/components-*.yaml placeholders
- [ ] T008 Create .gitignore for Python (__pycache__, venv, .env) and Node.js (node_modules, .next, dist)
- [ ] T009 Create README.md with architecture overview, setup instructions, deployment guide

---

## Phase 2: Foundational Infrastructure (Blocking Prerequisites)

**Purpose**: Core infrastructure required before ANY user story implementation

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database & Persistence

- [ ] T010 Create PostgreSQL schema migration framework: Alembic or similar in services/shared/migrations/
- [ ] T011 Create base database models: services/shared/models/base.py with SQLAlchemy declarative base, ID generation, timestamps
- [ ] T012 [P] Create Dapr configuration files: k8s/dapr/components-pubsub.yaml (Kafka), components-state.yaml (PostgreSQL), components-secrets.yaml (K8s Secrets), components-jobs.yaml (Jobs API)
- [ ] T013 Create Dapr client utilities: services/shared/dapr_utils/client.py with Pub/Sub, State, Service Invocation, Secrets helpers

### API & Middleware Infrastructure

- [ ] T014 [P] Setup FastAPI base in each service: services/{task,notification,audit}-service/src/main.py with CORS, error handling, request logging
- [ ] T015 Create authentication/authorization middleware: services/shared/middleware/auth.py (mock/stub for Phase V - real auth handled by external service)
- [ ] T016 [P] Create shared error handling: services/shared/exceptions/handlers.py with standard error response format
- [ ] T017 [P] Create shared logging configuration: services/shared/logging/config.py with structured logging (JSON format for K8s)

### Event-Driven Infrastructure

- [ ] T018 Create Kafka topic definitions: k8s/kafka/topics.yaml (task-events, reminders, task-updates, audit-events) or script to create topics in Strimzi/Docker Compose
- [ ] T019 Create Pydantic event schemas: services/shared/models/events.py with TaskCreatedEvent, TaskUpdatedEvent, ReminderCreatedEvent, etc. (with versioning)
- [ ] T020 [P] Create Dapr Pub/Sub publisher helper: services/shared/dapr_utils/publisher.py for publishing events from any service
- [ ] T021 [P] Create Dapr Pub/Sub subscriber pattern: services/shared/dapr_utils/subscriber.py for consumer setup in services

### Frontend Infrastructure

- [ ] T022 [P] Setup Next.js: frontend/next.config.js, package.json with dependencies (React, TypeScript, Axios, React Query), tsconfig.json
- [ ] T023 [P] Create TypeScript types: frontend/src/types/index.ts with Task, Reminder, RecurringPattern, Tag, TaskEvent interfaces
- [ ] T024 [P] Create React Context: frontend/src/context/{TaskContext.tsx, AuthContext.tsx, NotificationContext.tsx}
- [ ] T025 [P] Create custom React hooks: frontend/src/hooks/{useTask.ts, useTasks.ts, useReminders.ts}
- [ ] T026 Create API client services: frontend/src/services/{taskService.ts, auditService.ts} with Dapr Service Invocation
- [ ] T027 [P] Create frontend layout: frontend/src/components/{Layout.tsx, Sidebar.tsx, Header.tsx} with routing structure

### Docker & Kubernetes Setup

- [ ] T028 Build Docker images: Create Dockerfile for each service in services/{task,notification,audit}-service/Dockerfile (Python 3.11 slim base)
- [ ] T029 Create Helm charts: k8s/helm/{task-service,notification-service,audit-service,frontend}-chart/ with values.yaml, templates/{deployment.yaml,service.yaml,configmap.yaml}
- [ ] T030 [P] Configure Dapr sidecar injection: Update Helm values to enable Dapr annotations (dapr.io/enabled: "true", dapr.io/app-id, dapr.io/app-port)
- [ ] T031 Create Minikube deployment script: k8s/minikube/deploy.sh for local K8s setup

**Checkpoint**: Foundation complete - all 4 user stories can now be implemented in parallel

---

## Phase 3: User Story 1 - Create and Manage Daily Tasks (Priority: P1) 🎯 MVP

**Goal**: Enable users to create, view, update, and delete tasks with title, description, due date, and priority

**Independent Test**: User can create task → view task list → update task → mark complete → delete task. All changes persist and are immediately visible.

**Acceptance Scenarios** (from spec.md):
1. Create task with title, due date, priority → appears in list immediately
2. Update task priority → change reflected immediately and persisted
3. Mark task complete → moves to completed section
4. Delete task with confirmation → removed and audit log entry created

### Models for User Story 1

- [ ] T032 [P] [US1] Create Task model: services/task-service/src/models/task.py with fields (id, user_id, title, description, due_date, priority, status, created_at, created_by, updated_at, updated_by, deleted_at)
- [ ] T033 [P] [US1] Create database migration for Task table: services/task-service/alembic/versions/001_create_tasks.py with indexes on (user_id, status), (user_id, due_date)
- [ ] T034 [US1] Create TaskSchema (Pydantic): services/task-service/src/schemas/task.py with create_task, update_task, task_response schemas

### Services for User Story 1

- [ ] T035 [US1] Implement TaskService: services/task-service/src/services/task_service.py with methods: create_task, get_task, get_tasks (with filtering), update_task, delete_task, mark_complete
- [ ] T036 [US1] Add event publishing to TaskService: When task created/updated/completed/deleted, publish to `task-events` topic via Dapr Pub/Sub
- [ ] T037 [US1] Implement task validation: Validate title (1-255 chars), due_date (future, ISO 8601), priority (Low/Medium/High), status transitions

### API Endpoints for User Story 1

- [ ] T038 [P] [US1] Create FastAPI routes in services/task-service/src/api/tasks.py:
  - POST /tasks - Create task
  - GET /tasks - List tasks (with pagination)
  - GET /tasks/{id} - Get task detail
  - PUT /tasks/{id} - Update task
  - DELETE /tasks/{id} - Delete task (soft delete)
  - POST /tasks/{id}/complete - Mark complete

- [ ] T039 [US1] Add request/response validation: Use Pydantic schemas, return 400 for invalid input, 404 for not found, 422 for unprocessable
- [ ] T040 [US1] Add error handling: Catch exceptions in routes, return appropriate HTTP status codes with error messages

### Frontend for User Story 1

- [ ] T041 [P] [US1] Create TaskForm component: frontend/src/components/TaskForm.tsx with inputs for title, description, due_date, priority, submit handling
- [ ] T042 [P] [US1] Create TaskList component: frontend/src/components/TaskList.tsx displaying tasks, status indicator, delete button
- [ ] T043 [P] [US1] Create TaskDetail component: frontend/src/components/TaskDetail.tsx showing full task info, edit/delete buttons
- [ ] T044 [US1] Implement task page: frontend/src/pages/tasks.tsx with layout, form, list, detail view integration
- [ ] T045 [US1] Implement task API calls: frontend/src/services/taskService.ts with methods: createTask, getTasks, getTask, updateTask, deleteTask, markComplete
- [ ] T046 [US1] Add loading/error states: Frontend loading spinners, error messages for failed API calls
- [ ] T047 [US1] Add task form validation: Frontend validation (title required, due_date format, priority enum)

### Audit Logging for User Story 1

- [ ] T048 [US1] Implement audit log consumer: services/audit-service/src/services/event_consumer.py subscribing to `task-events` from Dapr Pub/Sub
- [ ] T049 [US1] Create TaskEvent model: services/audit-service/src/models/task_event.py (immutable, append-only)
- [ ] T050 [US1] Create database migration for TaskEvent table: services/audit-service/alembic/versions/001_create_task_events.py with index on (task_id, timestamp)
- [ ] T051 [US1] Implement event logging: When task.created/updated/completed/deleted events received, append immutable TaskEvent record

### Integration for User Story 1

- [ ] T052 [US1] Test task creation end-to-end: Create task via API → verify persisted in database → verify event published → verify audit log entry created
- [ ] T053 [US1] Test task list filtering: Create 3 tasks, filter by status (New, Complete) → verify correct tasks returned
- [ ] T054 [US1] Test task update: Update task priority → verify event published → verify audit log shows change
- [ ] T055 [US1] Test soft delete: Delete task → verify deleted_at set → verify still in database → verify audit log shows deletion

**Checkpoint**: User Story 1 complete and independently testable. MVP feature ready.

---

## Phase 4: User Story 2 - Organize Tasks with Tags and Filters (Priority: P2)

**Goal**: Enable users to tag tasks, filter by tags/priority, search by title/description, sort by due date/priority

**Independent Test**: Create tasks, add tags, filter by tag → see only tagged tasks. Search for keyword → find matching tasks. Sort by due date → see chronological order.

**Acceptance Scenarios** (from spec.md):
1. Add tags to tasks (e.g., "Project-A") → tags display visually
2. Filter by tag "Project-A" → see only tagged tasks
3. Filter by priority "High" + tag → see intersection
4. Search "API integration" → find tasks with matching title/description
5. Sort by due date → chronological order

### Models for User Story 2

- [ ] T056 [P] [US2] Create TaskTag model: services/task-service/src/models/task_tag.py with fields (id, task_id, user_id, tag_name, color, created_at)
- [ ] T057 [US2] Create database migration for TaskTag table: services/task-service/alembic/versions/002_create_task_tags.py with indexes on (user_id, tag_name), (task_id)
- [ ] T058 [P] [US2] Update Task model: Add tags relationship/array field (depends on T032)

### Services for User Story 2

- [ ] T059 [US2] Implement TagService: services/task-service/src/services/tag_service.py with methods: add_tag, remove_tag, list_tags_for_user, get_tasks_by_tag
- [ ] T060 [US2] Extend TaskService with filtering/search/sorting: Add methods: get_tasks_filtered (by tag, priority, status), search_tasks (full-text on title/description), get_tasks_sorted (by due_date, priority, created_at)

### API Endpoints for User Story 2

- [ ] T061 [P] [US2] Add tag endpoints in services/task-service/src/api/tags.py:
  - POST /tasks/{id}/tags - Add tag to task
  - DELETE /tasks/{id}/tags/{tag_name} - Remove tag
  - GET /tasks - Extended with query params: ?tag=Project-A&priority=High&search=API&sort_by=due_date

- [ ] T062 [US2] Implement filtering logic: Filter handler in task service returns only tasks matching ALL criteria (tag AND priority if both provided)

### Frontend for User Story 2

- [ ] T063 [P] [US2] Create TagInput component: frontend/src/components/TagInput.tsx for adding/removing tags
- [ ] T064 [P] [US2] Create TaskFilter component: frontend/src/components/TaskFilter.tsx with dropdowns/checkboxes for tag, priority, sort options
- [ ] T065 [P] [US2] Create SearchBar component: frontend/src/components/SearchBar.tsx for full-text search
- [ ] T066 [US2] Extend TaskList component: Add filtering/sorting display, clear filters button
- [ ] T067 [US2] Implement filter state management: frontend/src/hooks/useTaskFilter.ts for managing filter state (tags, priority, search, sort)
- [ ] T068 [US2] Implement tag API calls: frontend/src/services/taskService.ts extended with: addTag, removeTag, getTasksByTag, searchTasks, sortTasks
- [ ] T069 [US2] Add filter UI: frontend/src/pages/tasks.tsx shows filter panel, applies filters in real-time

**Checkpoint**: User Story 2 complete. Tags, filtering, search, sorting functional.

---

## Phase 5: User Story 3 - Set Reminders for Upcoming Tasks (Priority: P2)

**Goal**: Automatically send reminders at user-specified times before task due date (1 hour, 24 hours, custom)

**Independent Test**: Create task with due date → set reminder time (24h before) → at scheduled time, user receives in-app notification. Click notification → opens task, marks reminder as acknowledged.

**Acceptance Scenarios** (from spec.md):
1. Create task with due date 2025-12-31 17:00 → at 2025-12-30 17:00, receive reminder "Task due tomorrow: [title]"
2. Click reminder notification → task detail opens, reminder marked acknowledged
3. Edit task, change reminder to "2 hours before" → future reminders use new timing
4. Reminder appears as non-blocking in-app notification

### Models for User Story 3

- [ ] T070 [P] [US3] Create Reminder model: services/notification-service/src/models/reminder.py with fields (id, task_id, user_id, due_at, remind_at, status, retry_count, max_retries, last_retry_at, acknowledged_at, created_at, created_by)
- [ ] T071 [US3] Create database migration for Reminder table: services/notification-service/alembic/versions/001_create_reminders.py with indexes on (user_id, remind_at, status)
- [ ] T072 [US3] Create NotificationLog model: services/notification-service/src/models/notification_log.py for tracking delivered/failed notifications

### Services for User Story 3

- [ ] T073 [US3] Implement ReminderService: services/notification-service/src/services/reminder_service.py with methods: create_reminder, get_reminder, reschedule_reminder, mark_acknowledged, get_pending_reminders
- [ ] T074 [US3] Implement reminder scheduling via Dapr Jobs API: services/notification-service/src/services/reminder_service.py → schedule_reminder_job (calls Dapr Jobs API at remind_at time)
- [ ] T075 [US3] Implement job handler for reminders: services/notification-service/src/jobs/job_handler.py with handle_job_reminder endpoint called by Dapr Jobs API
- [ ] T076 [US3] Implement notification delivery: When job fires, send in-app notification via Dapr Pub/Sub to `reminders` topic

### Event Integration for User Story 3

- [ ] T077 [US3] Subscribe to task-events in Notification Service: Listen for task.created, task.updated events
- [ ] T078 [US3] Auto-create reminder on task creation: When task.created event received, create default reminder (24h before due_date if due_date set)
- [ ] T079 [US3] Auto-reschedule on task update: When task.updated event received with new due_date, update corresponding reminder

### Retry Logic for User Story 3

- [ ] T080 [US3] Implement retry mechanism: If reminder delivery fails, retry with exponential backoff (max 3 retries)
- [ ] T081 [US3] Log failed reminders: Record failed delivery in NotificationLog, allow user to view "missed reminders" in UI

### Frontend for User Story 3

- [ ] T082 [P] [US3] Create ReminderSettings component: frontend/src/components/ReminderSettings.tsx with options: "1 hour before", "24 hours before", "at due time", custom time picker
- [ ] T083 [US3] Add reminder to TaskForm: Integrate ReminderSettings into TaskForm for setting reminder when creating/editing task
- [ ] T083 [US3] Implement notification display: frontend/src/components/NotificationCenter.tsx showing in-app notifications from `reminders` topic (via WebSocket)
- [ ] T084 [US3] Add notification click handler: Click notification → opens task detail, marks reminder acknowledged
- [ ] T085 [US3] Implement reminder API calls: frontend/src/services/reminderService.ts with: createReminder, updateReminder, acknowledgeReminder, getReminders
- [ ] T086 [US3] Add reminder history: Show "missed reminders" and "past reminders" in task detail page

### Testing for User Story 3

- [ ] T087 [US3] Test reminder creation: Create task with due_date → verify reminder created with correct remind_at time
- [ ] T088 [US3] Test reminder scheduling: Verify Dapr Jobs API called with correct dueTime
- [ ] T089 [US3] Test reminder delivery: Simulate job trigger → verify notification published to `reminders` topic → verify in-app notification appears
- [ ] T090 [US3] Test retry logic: Simulate failed delivery → verify retry attempts, exponential backoff, max_retries respected

**Checkpoint**: User Story 3 complete. Reminders functional and deliverable.

---

## Phase 6: User Story 4 - Create Recurring Tasks (Priority: P2)

**Goal**: Allow users to create recurring task patterns (daily, weekly, monthly, yearly) that automatically spawn next instances

**Independent Test**: Create recurring task "Weekly standup" on Monday 10:00 → mark complete → next Monday instance created automatically. Recurring label shown. Can end recurrence.

**Acceptance Scenarios** (from spec.md):
1. Create task "Weekly team standup", set recur "every Monday 10:00" → shows "Recurring weekly" label, first instance created
2. Mark task complete → next instance created automatically, audit log shows "Task auto-created from recurring pattern"
3. Edit recurring task, apply to all future instances → current and future updated, past instances unchanged
4. End recurrence → no new instances created, existing instances visible in audit log

### Models for User Story 4

- [ ] T091 [P] [US4] Create RecurringPattern model: services/task-service/src/models/recurring_pattern.py with fields (id, user_id, original_task_id, frequency, interval, start_date, recurrence_end_date, next_spawn_date, last_spawned_at, created_at, created_by, is_active)
- [ ] T092 [US4] Create database migration for RecurringPattern table: services/task-service/alembic/versions/003_create_recurring_patterns.py with indexes on (user_id, is_active, next_spawn_date)
- [ ] T093 [P] [US4] Update Task model: Add recurring_pattern_id, parent_task_id fields to link spawned tasks to pattern (depends on T032)

### Services for User Story 4

- [ ] T094 [US4] Implement RecurringTaskService: services/task-service/src/services/recurring_task_service.py with methods: create_pattern, get_pattern, update_pattern, end_pattern, calculate_next_spawn_date
- [ ] T095 [US4] Implement spawn logic: When task.completed event received, if task has recurring_pattern_id, calculate next_spawn_date, create new task instance
- [ ] T096 [US4] Implement frequency calculation: Support daily, weekly, monthly, yearly, custom intervals (every N days/weeks/etc)
- [ ] T097 [US4] Implement pattern end logic: When pattern marked inactive, stop spawning new instances (existing tasks remain)

### Event Integration for User Story 4

- [ ] T098 [US4] Listen to task.completed events: When task marked complete, check for recurring_pattern_id
- [ ] T099 [US4] Auto-spawn next instance: If pattern exists and is active, create new task for next_spawn_date, publish task.created event
- [ ] T100 [US4] Audit spawned tasks: Log "Task auto-created from recurring pattern" in audit log with pattern_id reference

### API Endpoints for User Story 4

- [ ] T101 [P] [US4] Add recurring task endpoints in services/task-service/src/api/recurring.py:
  - POST /tasks/{id}/recur - Create recurring pattern from existing task
  - GET /recurring/{id} - Get pattern detail
  - PUT /recurring/{id} - Update pattern (frequency, interval, end_date, apply to future instances)
  - DELETE /recurring/{id} - End recurrence

### Frontend for User Story 4

- [ ] T102 [P] [US4] Create RecurrenceForm component: frontend/src/components/RecurrenceForm.tsx with inputs: frequency (daily/weekly/monthly/yearly), interval (every N), end_date (optional)
- [ ] T103 [US4] Add recurrence to TaskForm: Integrate RecurrenceForm into TaskForm (optional section)
- [ ] T104 [US4] Show recurring label: TaskList displays "Recurring every Monday" badge for recurring tasks
- [ ] T105 [US4] Implement recurrence API calls: frontend/src/services/taskService.ts extended with: createPattern, updatePattern, endPattern, getPattern
- [ ] T106 [US4] Add pattern editor: frontend/src/pages/recurring.tsx for viewing/editing/ending patterns
- [ ] T107 [US4] Add spawn confirmation: When task completed, show "Next task will be created for [next_spawn_date]" confirmation

### Testing for User Story 4

- [ ] T108 [US4] Test pattern creation: Create pattern for "every Monday" → verify next_spawn_date calculated correctly
- [ ] T109 [US4] Test auto-spawn: Mark task complete → verify next task created with correct due_date, audit log updated
- [ ] T110 [US4] Test multiple spawns: Mark task complete 3 times → verify 3 new instances created with correct dates
- [ ] T111 [US4] Test pattern end: End pattern → verify no new instances spawned on subsequent completions

**Checkpoint**: User Story 4 complete. Recurring tasks fully functional.

---

## Phase 7: User Story 5 - View Full Task History and Audit Logs (Priority: P3)

**Goal**: Provide immutable audit trail showing all task mutations with timestamps, user attribution, before/after values

**Independent Test**: Perform task operations (create, update, complete, delete) → view audit log → verify all operations recorded with timestamps, user, change details

**Acceptance Scenarios** (from spec.md):
1. Click "View History" on task → see chronological list of all changes with timestamps and user names
2. View task updated 5 times → each entry shows "Priority changed from Low to High" (before/after)
3. Export audit log → CSV/JSON with all operations, timestamps, suitable for regulatory review
4. Task deleted → deletion recorded in audit log, task data visible in history (soft delete)

### Models for User Story 5

- [ ] T112 [P] [US5] Create TaskEvent model (immutable): services/audit-service/src/models/task_event.py with fields (id, task_id, event_type, event_data JSON, timestamp, user_id, source)
- [ ] T113 [US5] Create database migration for TaskEvent table: services/audit-service/alembic/versions/001_create_task_events.py with append-only constraint, indexes on (task_id, timestamp), (user_id, timestamp)
- [ ] T114 [P] [US5] Create AuditLog model (high-level summary): services/audit-service/src/models/audit_log.py for compliance reporting

### Services for User Story 5

- [ ] T115 [US5] Implement EventLogService: services/audit-service/src/services/event_log_service.py with methods: append_event (immutable), get_task_history, get_user_history, search_audit_log, export_audit_log
- [ ] T116 [US5] Implement append-only persistence: Verify no updates/deletes allowed on TaskEvent table, only INSERT
- [ ] T117 [US5] Implement Kafka consumer: Subscribe to all topics (task-events, reminders, task-updates), append to task_events table

### API Endpoints for User Story 5

- [ ] T118 [P] [US5] Add audit endpoints in services/audit-service/src/api/audit.py:
  - GET /audit/tasks/{id}/history - Get all events for one task
  - GET /audit/users/{user_id}/history - Get all events for one user
  - GET /audit/search - Search audit log (with date range, user filter, event type filter)
  - GET /audit/export?format=csv|json - Export audit log

### Frontend for User Story 5

- [ ] T119 [P] [US5] Create TaskHistory component: frontend/src/components/TaskHistory.tsx displaying chronological list of events with timestamps, user names, changes
- [ ] T120 [US5] Add history view to task detail: frontend/src/pages/tasks/[id].tsx shows task detail + TaskHistory panel (expandable)
- [ ] T121 [US5] Create AuditLog page: frontend/src/pages/audit.tsx with search, filter, export UI
- [ ] T122 [US5] Implement audit API calls: frontend/src/services/auditService.ts with: getTaskHistory, getUserHistory, searchAuditLog, exportAuditLog
- [ ] T123 [US5] Add export functionality: Download audit log as CSV or JSON file

### Compliance & Immutability for User Story 5

- [ ] T124 [US5] Implement immutability checks: Database-level constraints (no UPDATE/DELETE on task_events), application-level verification
- [ ] T125 [US5] Document audit trail: Create audit.md in specs/ documenting TaskEvent schema, audit trail format, immutability guarantees

### Testing for User Story 5

- [ ] T126 [US5] Test event recording: Perform CRUD operations, verify all events appended to task_events table
- [ ] T127 [US5] Test history retrieval: Get task history, verify all events in chronological order with correct timestamps
- [ ] T128 [US5] Test soft delete: Delete task, verify deletion recorded, task data accessible in history
- [ ] T129 [US5] Test immutability: Attempt UPDATE/DELETE on task_events, verify rejected by database

**Checkpoint**: User Story 5 complete. Full audit trail functional.

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Performance optimization, observability, deployment readiness

### Performance & Caching

- [ ] T130 [P] Add database indexes: Verify all indexes from data-model.md created (user_id, status; user_id, due_date; user_id, tag_name; task_id, timestamp)
- [ ] T131 [P] Implement query optimization: Add pagination to list endpoints (default limit 50, max 500)
- [ ] T132 [P] Add caching layer (optional): services/shared/dapr_utils/cache.py for caching task lists, tags via Dapr state (optional Redis)

### Observability

- [ ] T133 [P] Implement structured logging: All services log in JSON format with request_id, user_id, operation, status
- [ ] T134 [P] Add metrics collection: Services emit metrics for: task creation rate, reminder delivery rate, API latency (p50, p95, p99)
- [ ] T135 [P] Create Prometheus rules: k8s/monitoring/prometheus-rules.yaml for alerting on slow queries, failed reminders, high latency
- [ ] T136 [P] Create Grafana dashboards: k8s/monitoring/grafana/dashboards/ with task volume, reminder delivery, service health

### Testing & Quality

- [ ] T137 [P] Write unit tests: services/{task,notification,audit}-service/tests/unit/ with >80% coverage for services
- [ ] T138 [P] Write integration tests: services/{task,notification,audit}-service/tests/integration/ testing Dapr Pub/Sub, event flow, database persistence
- [ ] T139 [P] Write contract tests: services/{task,notification,audit}-service/tests/contract/ for API endpoints (request/response format)
- [ ] T140 [P] Add E2E tests: frontend/tests/e2e/ with Playwright testing user workflows (create task → filter → delete)

### Kubernetes Deployment

- [ ] T141 Add resource limits: Update Helm values with CPU/memory requests and limits for each service
- [ ] T142 [P] Create ingress configuration: k8s/helm/frontend-chart/templates/ingress.yaml for external access
- [ ] T143 [P] Add health checks: Update FastAPI services with /health and /readiness endpoints
- [ ] T144 Add secret management: k8s/secrets/ with PostgreSQL credentials, Kafka credentials (for Redpanda Cloud), OpenAI API key (future)

### Documentation

- [ ] T145 [P] Create architecture diagram: docs/architecture.md with ASCII diagram of services, topics, dependencies
- [ ] T146 [P] Create API documentation: Generate OpenAPI specs for each service, publish Swagger UI at /docs
- [ ] T147 [P] Create runbook: docs/runbook.md with troubleshooting (failed reminders, slow queries, service crashes)
- [ ] T148 Create deployment guide: docs/deployment.md with step-by-step instructions for Minikube, GKE, AKS, OKE

### CI/CD Configuration

- [ ] T149 Configure GitHub Actions: .github/workflows/build.yml to run tests, build Docker images, push to registry
- [ ] T150 [P] Add deployment workflows: .github/workflows/deploy-{minikube,gke}.yml for automated deployments
- [ ] T151 Add secret scanning: GitHub Actions to scan commits for exposed API keys, credentials

**Checkpoint**: All cross-cutting concerns complete. Ready for production deployment.

---

## Task Summary

**Total Tasks**: 151

**By User Story**:
- Phase 1 (Setup): T001-T009 (9 tasks)
- Phase 2 (Foundational): T010-T031 (22 tasks)
- Phase 3 (US1 - Task CRUD): T032-T055 (24 tasks) ← MVP
- Phase 4 (US2 - Tags/Filters): T056-T069 (14 tasks)
- Phase 5 (US3 - Reminders): T070-T090 (21 tasks)
- Phase 6 (US4 - Recurring): T091-T111 (21 tasks)
- Phase 7 (US5 - Audit): T112-T129 (18 tasks)
- Phase 8 (Polish): T130-T151 (22 tasks)

**Parallelizable Tasks** (marked [P]): ~60 tasks can run in parallel after Phase 2

---

## Implementation Strategy

### MVP (Phase V.0)
- Complete Phase 1-2 (Setup + Foundation)
- Complete Phase 3 (User Story 1: Task CRUD)
- **Deliverable**: Functional task management (create, view, update, delete)
- **Deployment**: Docker Compose locally, Helm to Minikube

### Phase V.1
- Complete Phase 4 (User Story 2: Tags/Filters/Search)
- Complete Phase 5 (User Story 3: Reminders)
- **Deliverable**: Task organization + proactive notifications

### Phase V.2
- Complete Phase 6 (User Story 4: Recurring)
- Complete Phase 7 (User Story 5: Audit)
- **Deliverable**: Full advanced features + compliance

### Phase V.3
- Complete Phase 8 (Polish + Cross-Cutting)
- Production-grade observability, performance, tests
- **Deliverable**: Production-ready deployment to AKS/GKE/OKE

---

## Dependencies & Execution

**Critical Path** (blocking dependencies):
1. Phase 1 → Phase 2 (Setup before Foundation)
2. Phase 2 → Any User Story (Foundation required before stories)
3. Phase 3 → Phase 4-7 (Task CRUD foundation for other stories)
4. All Stories → Phase 8 (Polish after feature completion)

**Parallel Execution** (can run simultaneously after Foundation):
- Phase 3, 4, 5, 6, 7 can run in parallel (independent features)
- Within each phase, [P] marked tasks can run in parallel

**Example Parallel Timeline**:
```
T001-T009 → T010-T031 → (T032-T055 || T056-T069 || T070-T090 || T091-T111 || T112-T129) → T130-T151
Setup        Foundation  Tasks (P3-P7 in parallel, ~21 days)              Polish
(1 day)      (3 days)    (can overlap, ~2-3 weeks)                        (1 week)
Total: ~4 weeks for MVP + all features
```

---

## Notes

- **Tests**: Test tasks (T010, T011, T087, T108, T126) are OPTIONAL examples. Include only if TDD approach preferred.
- **Files**: All file paths are absolute to services/, frontend/, k8s/ per plan.md structure
- **Dapr**: All tasks assume Dapr is running (sidecar injection in K8s, Docker Compose locally)
- **Versions**: Task updates will be tracked in git commits (each completed task = commit with T-ID reference)

