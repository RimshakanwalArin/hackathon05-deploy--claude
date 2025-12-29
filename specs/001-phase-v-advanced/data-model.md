# Data Model: Phase V - Advanced Cloud Deployment

**Date**: 2025-12-29
**Status**: Phase 1 Design Output
**Reference**: [spec.md](spec.md) → [plan.md](plan.md)

---

## Entity Relationship Diagram (Conceptual)

```
User (external auth service)
  ├─ owns multiple Tasks
  ├─ owns multiple RecurringPatterns
  ├─ owns multiple Reminders
  └─ owns multiple Tags

Task
  ├─ may have one RecurringPattern (if recurring)
  ├─ may have multiple Reminders (scheduled notifications)
  ├─ may have multiple Tags (categorical labels)
  └─ may spawn from RecurringPattern (parent task)

RecurringPattern
  ├─ belongs to one Task (original task that recurs)
  └─ spawns multiple Tasks (next instances)

Reminder
  ├─ belongs to one Task
  └─ triggers NotificationLog entries

TaskEvent (Immutable Audit)
  ├─ records one Task mutation
  └─ created by user or system (auto-recurrence)

AuditLog (Append-Only)
  ├─ contains all TaskEvents
  └─ maintained by Audit Service
```

---

## Detailed Entity Definitions

### 1. Task

**Purpose**: Core unit of work managed by users.

**Ownership**: Task Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK, unique | Unique task identifier |
| user_id | UUID | Yes | FK (auth service) | User who owns the task |
| title | VARCHAR(255) | Yes | NOT NULL | Task name/title |
| description | TEXT | No | 0-5000 chars | Detailed task description |
| due_date | TIMESTAMP | No | future date | When task is due (ISO 8601 UTC) |
| priority | ENUM | Yes | Low/Medium/High | Task priority level |
| status | ENUM | Yes | New/In Progress/Complete/Archived | Current task state |
| created_at | TIMESTAMP | Yes | NOW() | Creation timestamp (UTC) |
| created_by | UUID | Yes | user_id or 'system' | User or system that created task |
| updated_at | TIMESTAMP | Yes | NOW() on update | Last modification timestamp |
| updated_by | UUID | Yes | user_id or 'system' | User or system that last modified |
| deleted_at | TIMESTAMP | No | soft delete marker | NULL = active; non-NULL = deleted |
| recurring_pattern_id | UUID | No | FK to RecurringPattern | If task is recurring, link to pattern |
| parent_task_id | UUID | No | FK to Task | If spawned from recurring, link to parent |

**Validation Rules**:
- Title: Required, 1-255 characters, non-empty
- Due date: If provided, must be in future (>= now) and <= 10 years from now
- Priority: One of {Low, Medium, High}
- Status: Follows lifecycle: New → In Progress → Complete → Archived
- Created_by: If system-generated (recurring spawn), set to 'system-task-generator'

**State Transitions**:
```
New ──[user starts]──> In Progress
  │                        │
  └───[user completes]─────┘
  │                        │
  └───[next recurrence]────┘
  │
Complete ──[user archives]──> Archived
```

**Indexes** (for performance):
- (user_id, status)
- (user_id, due_date)
- (user_id, created_at)
- (recurring_pattern_id) - for finding spawned tasks

---

### 2. RecurringPattern

**Purpose**: Configuration for automatically spawning recurring task instances.

**Ownership**: Task Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK | Pattern identifier |
| user_id | UUID | Yes | FK | User who owns pattern |
| original_task_id | UUID | Yes | FK to Task | The task that recurs |
| frequency | ENUM | Yes | daily/weekly/monthly/yearly/custom | Recurrence frequency |
| interval | INT | Yes | 1+ | Every N days/weeks/etc |
| start_date | TIMESTAMP | Yes | now() | When recurrence begins |
| recurrence_end_date | TIMESTAMP | No | optional | When recurrence stops (if finite) |
| next_spawn_date | TIMESTAMP | Yes | future | When next instance should be created |
| last_spawned_at | TIMESTAMP | No | previous spawn time | For tracking |
| created_at | TIMESTAMP | Yes | NOW() | When pattern created |
| created_by | UUID | Yes | user_id | User who created pattern |
| is_active | BOOLEAN | Yes | TRUE | Can be disabled without deleting |

**Validation Rules**:
- Frequency: One of {daily, weekly, monthly, yearly, custom}
- Interval: Positive integer (1, 2, 3, ...)
- next_spawn_date: Must be >= now
- recurrence_end_date: If set, must be > next_spawn_date
- Spawn logic: When current task completes, next_spawn_date becomes now, task spawned automatically

**Example Patterns**:
- Daily standup: frequency=daily, interval=1, next_spawn_date=tomorrow 10:00 AM
- Biweekly review: frequency=weekly, interval=2, next_spawn_date=2 weeks from now
- Monthly report: frequency=monthly, interval=1, next_spawn_date=1st of next month

**Indexes**:
- (user_id, is_active, next_spawn_date) - for finding tasks to spawn

---

### 3. Reminder

**Purpose**: Scheduled notification for upcoming task due dates.

**Ownership**: Notification Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK | Reminder identifier |
| task_id | UUID | Yes | FK to Task | Task this reminder is for |
| user_id | UUID | Yes | FK | User to notify |
| due_at | TIMESTAMP | Yes | task.due_date | When task is due |
| remind_at | TIMESTAMP | Yes | < due_at | When to send reminder notification |
| status | ENUM | Yes | pending/sent/acknowledged/failed | Current reminder state |
| retry_count | INT | Yes | 0+ | Number of failed delivery retries |
| max_retries | INT | Yes | 3 | Maximum retry attempts before giving up |
| last_retry_at | TIMESTAMP | No | on retry | Last retry timestamp |
| acknowledged_at | TIMESTAMP | No | on acknowledge | When user acknowledged reminder |
| created_at | TIMESTAMP | Yes | NOW() | When reminder created |
| created_by | UUID | Yes | usually 'system' | User or system creating reminder |

**Validation Rules**:
- remind_at: Must be < due_at (can't remind after due)
- status: One of {pending, sent, acknowledged, failed}
- retry_count: 0 initially, incremented on failed delivery
- Reminders can be customized: 1 hour before, 24 hours before, at due time, etc.

**State Machine**:
```
pending ──[at remind_at time]──> sent
  │                              │
  └──[delivery fails]────────────┘
                                  │
                    ┌─────────────┘
                    │
                 failed ──[after max_retries] stop
```

**Indexes**:
- (user_id, remind_at, status) - for finding pending reminders to send
- (task_id) - for finding all reminders for a task

---

### 4. TaskEvent (Immutable Audit Record)

**Purpose**: Immutable record of every task mutation for audit trail and compliance.

**Ownership**: Audit Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK, immutable | Event identifier |
| task_id | UUID | Yes | FK | Task that changed |
| event_type | ENUM | Yes | created/updated/completed/deleted | Type of event |
| event_data | JSONB | Yes | immutable | Full event payload (before/after values) |
| timestamp | TIMESTAMP | Yes | immutable, UTC | When event occurred (UTC) |
| user_id | UUID | Yes | immutable | Who caused the event (or 'system') |
| source | VARCHAR | Yes | "user", "system", "api" | Source of event |

**Immutability Constraint**:
- Once inserted, no UPDATEs or DELETEs allowed
- Append-only table (only INSERT allowed)
- Implemented via database triggers or application-level enforcement

**Event Data Examples**:

`task.created`:
```json
{
  "task_id": 123,
  "title": "Design homepage",
  "priority": "High",
  "due_date": "2025-12-31T17:00:00Z"
}
```

`task.updated`:
```json
{
  "task_id": 123,
  "changes": {
    "priority": { "from": "High", "to": "Low" },
    "status": { "from": "New", "to": "In Progress" }
  }
}
```

`task.completed`:
```json
{
  "task_id": 123,
  "completed_at": "2025-12-29T14:32:00Z",
  "recurring_pattern_id": 456,
  "next_task_spawned": true,
  "next_task_id": 124
}
```

**Indexes** (for audit queries):
- (task_id, timestamp) - find history for one task
- (user_id, timestamp) - find history for one user
- (timestamp) - chronological audit trail

---

### 5. TaskTag

**Purpose**: Categorical labels for organizing and filtering tasks.

**Ownership**: Task Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK | Tag identifier |
| task_id | UUID | Yes | FK to Task | Task being tagged |
| user_id | UUID | Yes | FK | User who created tag |
| tag_name | VARCHAR(50) | Yes | 1-50 chars, user-specific | Tag label (e.g., "Project-A", "urgent") |
| color | VARCHAR(7) | No | hex color (#RRGGBB) | Optional UI color for tag |
| created_at | TIMESTAMP | Yes | NOW() | When tag was added |

**Validation Rules**:
- tag_name: 1-50 characters, alphanumeric + hyphen/underscore
- Tags are user-scoped (same user can reuse "Project-A" across tasks; different user has separate "Project-A")
- Soft delete: set task_id to NULL to delete tag without purging history

**Indexes**:
- (user_id, tag_name) - find all tasks with a tag
- (task_id) - find all tags for a task

**Usage Example**:
- Task 1: tags = ["Project-A", "urgent", "frontend"]
- Task 2: tags = ["Project-A", "research"]
- Filter: "Project-A" → shows Tasks 1 and 2

---

### 6. AuditLog (Append-Only Summary)

**Purpose**: High-level audit log for compliance and debugging.

**Ownership**: Audit Service

**Fields**:

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-----------|-------------|
| id | UUID | Yes | PK | Log entry ID |
| timestamp | TIMESTAMP | Yes | NOW(), UTC | When event occurred |
| user_id | UUID | Yes | FK | User performing action |
| action | VARCHAR | Yes | enum-like | Action type (create, update, delete, etc.) |
| resource_type | VARCHAR | Yes | "task", "reminder", "pattern" | What was modified |
| resource_id | UUID | Yes | ID of modified resource | Which task/reminder/pattern |
| details | JSONB | No | context data | Additional context |
| ip_address | VARCHAR | No | for security logging | Originating IP (optional) |

**Immutability**: Append-only, no updates/deletes.

**Indexes**:
- (user_id, timestamp) - audit by user
- (resource_type, resource_id, timestamp) - audit by resource

---

## Database Schema Summary

**Databases**: One PostgreSQL database with multiple schemas (per microservice)

### Schema: `tasks_schema` (Task Service)
```sql
CREATE TABLE tasks (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  due_date TIMESTAMP,
  priority ENUM NOT NULL,
  status ENUM NOT NULL,
  created_at TIMESTAMP NOT NULL,
  created_by UUID NOT NULL,
  updated_at TIMESTAMP NOT NULL,
  updated_by UUID NOT NULL,
  deleted_at TIMESTAMP,
  recurring_pattern_id UUID,
  parent_task_id UUID,
  FOREIGN KEY (user_id) REFERENCES auth.users(id),
  FOREIGN KEY (recurring_pattern_id) REFERENCES tasks_schema.recurring_patterns(id),
  FOREIGN KEY (parent_task_id) REFERENCES tasks_schema.tasks(id)
);

CREATE TABLE recurring_patterns (
  id UUID PRIMARY KEY,
  user_id UUID NOT NULL,
  original_task_id UUID NOT NULL,
  frequency VARCHAR NOT NULL,
  interval INT NOT NULL,
  start_date TIMESTAMP NOT NULL,
  recurrence_end_date TIMESTAMP,
  next_spawn_date TIMESTAMP NOT NULL,
  last_spawned_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL,
  created_by UUID NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  FOREIGN KEY (user_id) REFERENCES auth.users(id),
  FOREIGN KEY (original_task_id) REFERENCES tasks_schema.tasks(id)
);

CREATE TABLE task_tags (
  id UUID PRIMARY KEY,
  task_id UUID NOT NULL,
  user_id UUID NOT NULL,
  tag_name VARCHAR(50) NOT NULL,
  color VARCHAR(7),
  created_at TIMESTAMP NOT NULL,
  FOREIGN KEY (task_id) REFERENCES tasks_schema.tasks(id),
  FOREIGN KEY (user_id) REFERENCES auth.users(id)
);

CREATE INDEX idx_tasks_user_status ON tasks(user_id, status);
CREATE INDEX idx_tasks_user_due ON tasks(user_id, due_date);
CREATE INDEX idx_patterns_user_spawn ON recurring_patterns(user_id, is_active, next_spawn_date);
CREATE INDEX idx_tags_user_name ON task_tags(user_id, tag_name);
```

### Schema: `notifications_schema` (Notification Service)
```sql
CREATE TABLE reminders (
  id UUID PRIMARY KEY,
  task_id UUID NOT NULL,
  user_id UUID NOT NULL,
  due_at TIMESTAMP NOT NULL,
  remind_at TIMESTAMP NOT NULL,
  status VARCHAR NOT NULL,
  retry_count INT NOT NULL DEFAULT 0,
  max_retries INT NOT NULL DEFAULT 3,
  last_retry_at TIMESTAMP,
  acknowledged_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL,
  created_by UUID NOT NULL,
  FOREIGN KEY (user_id) REFERENCES auth.users(id)
);

CREATE INDEX idx_reminders_user_pending ON reminders(user_id, remind_at, status);
```

### Schema: `audit_schema` (Audit Service - Append-Only)
```sql
CREATE TABLE task_events (
  id UUID PRIMARY KEY,
  task_id UUID NOT NULL,
  event_type VARCHAR NOT NULL,
  event_data JSONB NOT NULL,
  timestamp TIMESTAMP NOT NULL DEFAULT NOW(),
  user_id UUID NOT NULL,
  source VARCHAR NOT NULL,
  FOREIGN KEY (user_id) REFERENCES auth.users(id)
);

CREATE INDEX idx_events_task_ts ON task_events(task_id, timestamp);
CREATE INDEX idx_events_user_ts ON task_events(user_id, timestamp);
```

---

## Key Design Principles

1. **Immutability**: TaskEvent and AuditLog are append-only for compliance and non-repudiation.
2. **Separation of Concerns**: Each microservice owns its schema and entities.
3. **Eventual Consistency**: Events flow async; cross-service reads may be stale (acceptable for audit logs).
4. **Soft Deletes**: Deletion doesn't remove data; marked as deleted with timestamp for recovery and audit.
5. **User Scoping**: All data is user-specific; no cross-user data sharing (single-user Phase V).
6. **Event Sourcing**: TaskEvent is the source of truth; replayed to rebuild state if needed.

