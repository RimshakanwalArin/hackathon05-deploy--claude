# T010-T014: Database Schema and Migrations

**Status**: ✅ COMPLETE
**Date**: 2025-12-29
**Tasks**: T010, T011, T012, T013, T014
**Phase**: Phase 2 Foundation (Database & Persistence)

---

## Overview

T010-T014 establishes the complete database schema for Phase V Task Management Service using SQLAlchemy ORM and Alembic migrations. The implementation includes:

- PostgreSQL schema with 6 core entities
- SQLAlchemy ORM models with relationships and constraints
- Alembic versioned migrations for schema management
- Database session management for FastAPI routes
- Support for audit trails and recurring reminders
- Comprehensive indexing for query performance

The database follows a database-per-service pattern, with complete autonomy for the Task Service.

---

## Database Architecture

### Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                       Task Service                          │
│                    PostgreSQL Database                      │
└─────────────────────────────────────────────────────────────┘

Task
├─ id (PK): String(36)
├─ user_id: String(36) [Index]
├─ title: String(255)
├─ description: Text
├─ due_date: DateTime
├─ priority: Enum(Low/Medium/High)
├─ status: Enum(New/In Progress/Complete/Archived)
├─ created_at: DateTime
└─ updated_at: DateTime

    │
    ├─→ Reminder (1:M)
    │   ├─ id (PK)
    │   ├─ task_id (FK)
    │   ├─ user_id
    │   ├─ reminder_time
    │   ├─ status: Enum(Pending/Sent/Dismissed)
    │   ├─ recurrence_rule_id (FK, nullable)
    │   └─ created_at, updated_at
    │
    ├─→ TaskEvent (1:M, append-only)
    │   ├─ id (PK)
    │   ├─ task_id (FK, nullable)
    │   ├─ user_id
    │   ├─ event_type: Enum(Created/Updated/Completed/...)
    │   ├─ old_values: Text (JSON)
    │   ├─ new_values: Text (JSON)
    │   ├─ changes: Text (JSON)
    │   ├─ source: String(50)
    │   ├─ ip_address: String(45)
    │   ├─ user_agent: String(255)
    │   └─ created_at (Index)
    │
    └─→ Tag (M:M via task_tag)
        ├─ id (PK)
        ├─ user_id
        ├─ name: String(50)
        ├─ color: String(7) [hex]
        ├─ description: Text
        └─ created_at, updated_at

RecurrenceRule
├─ id (PK)
├─ user_id
├─ frequency: Enum(Daily/Weekly/Bi-Weekly/Monthly)
├─ interval: Integer
├─ end_date: DateTime
├─ days_of_week: Integer (bitmask)
└─ created_at, updated_at
    │
    └─→ Reminder (1:M)
```

---

## Database Schema

### Core Tables

#### 1. Task Table

```sql
CREATE TABLE task (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    due_date TIMESTAMP WITHOUT TIME ZONE,
    priority task_priority_enum NOT NULL DEFAULT 'Medium',
    status task_status_enum NOT NULL DEFAULT 'New',
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for common queries
CREATE INDEX idx_task_user_id ON task(user_id);
CREATE INDEX idx_task_status ON task(status);
CREATE INDEX idx_task_priority ON task(priority);
CREATE INDEX idx_task_due_date ON task(due_date);
CREATE INDEX idx_task_created_at ON task(created_at);
CREATE INDEX idx_task_user_status ON task(user_id, status);  -- Composite for listing tasks
```

**Purpose**: Core entity representing user tasks

**Relationships**:
- 1:M with Reminder (one task can have many reminders)
- 1:M with TaskEvent (one task has many audit events)
- M:M with Tag (one task can have many tags)

**Constraints**:
- user_id: Required (all tasks must have owner)
- title: Required (max 255 chars)
- due_date: Optional (nullable)
- Enum fields enforce valid values at database level

#### 2. Reminder Table

```sql
CREATE TABLE reminder (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36) NOT NULL REFERENCES task(id) ON DELETE CASCADE,
    user_id VARCHAR(36) NOT NULL,
    reminder_time TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    status reminder_status_enum NOT NULL DEFAULT 'Pending',
    recurrence_rule_id VARCHAR(36) REFERENCES recurrence_rule(id),
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_reminder_task_id ON reminder(task_id);
CREATE INDEX idx_reminder_user_id ON reminder(user_id);
CREATE INDEX idx_reminder_status ON reminder(status);
CREATE INDEX idx_reminder_time ON reminder(reminder_time);
CREATE INDEX idx_reminder_user_status ON reminder(user_id, status);  -- For pending reminders
```

**Purpose**: Represent scheduled reminders for tasks

**States**:
- Pending: Reminder scheduled but not yet sent
- Sent: Reminder has been delivered
- Dismissed: User dismissed the reminder

**Cascade Delete**: When task is deleted, all reminders are deleted

**Recurrence**: Optional link to RecurrenceRule for repeating reminders

#### 3. RecurrenceRule Table

```sql
CREATE TABLE recurrence_rule (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    frequency recurrence_frequency_enum NOT NULL,
    interval INTEGER NOT NULL DEFAULT 1,
    end_date TIMESTAMP WITHOUT TIME ZONE,
    days_of_week INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_recurrence_rule_user_id ON recurrence_rule(user_id);
CREATE INDEX idx_recurrence_rule_frequency ON recurrence_rule(frequency);
```

**Purpose**: Configure recurrence patterns for reminders

**Fields**:
- frequency: Daily, Weekly, Bi-Weekly, Monthly
- interval: Repeat every N periods (e.g., interval=2 with Weekly = every 2 weeks)
- end_date: Optional date when recurrence stops (nullable = infinite)
- days_of_week: Bitmask for which days (Monday=1, Tuesday=2, ..., Sunday=64)

**Example**: Bi-weekly on Monday and Wednesday:
```
frequency: Weekly
interval: 2
days_of_week: 1 | 4 = 5  (Monday + Wednesday)
end_date: 2025-12-31
```

#### 4. TaskEvent Table (Append-Only Audit Trail)

```sql
CREATE TABLE task_event (
    id VARCHAR(36) PRIMARY KEY,
    task_id VARCHAR(36) REFERENCES task(id) ON DELETE SET NULL,
    user_id VARCHAR(36) NOT NULL,
    event_type task_event_type_enum NOT NULL,
    old_values TEXT,
    new_values TEXT,
    changes TEXT,
    source VARCHAR(50) NOT NULL DEFAULT 'API',
    ip_address VARCHAR(45),
    user_agent VARCHAR(255),
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_task_event_task_id ON task_event(task_id);
CREATE INDEX idx_task_event_user_id ON task_event(user_id);
CREATE INDEX idx_task_event_type ON task_event(event_type);
CREATE INDEX idx_task_event_created_at ON task_event(created_at);
CREATE INDEX idx_task_event_user_created ON task_event(user_id, created_at);  -- Audit trail by user
```

**Purpose**: Immutable audit trail of all task changes

**Key Characteristics**:
- Append-only (only INSERT, never UPDATE/DELETE)
- task_id can be NULL (if task deleted, event preserved)
- JSON fields store old/new values as strings
- Source field: API, Scheduled, System, Webhook
- IP address and user agent for compliance

**Event Types**:
- Created: Task created
- Updated: Task properties modified
- Completed: Task marked complete
- Archived: Task archived
- Deleted: Task deleted (separate event)
- ReminderSet: Reminder configured
- ReminderSent: Reminder delivered
- TagAdded: Tag applied to task
- TagRemoved: Tag removed from task

**Compliance**: Meets regulatory requirements for audit trails (immutable, timestamped, sourced)

#### 5. Tag Table

```sql
CREATE TABLE tag (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(7) NOT NULL DEFAULT '#808080',
    description TEXT,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, name)
);

CREATE INDEX idx_tag_user_id ON tag(user_id);
CREATE INDEX idx_tag_name ON tag(name);
CREATE INDEX idx_tag_user_name ON tag(user_id, name);
```

**Purpose**: User-defined tags for categorizing tasks

**Constraints**:
- Unique: A user cannot have two tags with the same name
- Color: Hex color for UI display (default: gray #808080)
- User-scoped: Each user has independent tag namespace

#### 6. TaskTag Association Table (Many-to-Many)

```sql
CREATE TABLE task_tag (
    task_id VARCHAR(36) NOT NULL REFERENCES task(id) ON DELETE CASCADE,
    tag_id VARCHAR(36) NOT NULL REFERENCES tag(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (task_id, tag_id)
);

CREATE INDEX idx_task_tag_task_id ON task_tag(task_id);
CREATE INDEX idx_task_tag_tag_id ON task_tag(tag_id);
```

**Purpose**: Link tasks to tags (many-to-many relationship)

**Cascade Delete**:
- Deleting task cascades to association (task deleted, all tag links removed)
- Deleting tag cascades to association (tag deleted, all task links removed)

---

## Files Created (T010-T014)

| Category | Files | Lines |
|----------|-------|-------|
| Models | `src/models/database.py` | 400+ |
| Models | `src/models/__init__.py` | 35 |
| Session Management | `src/database.py` | 100+ |
| Alembic Config | `alembic.ini` | 70 |
| Alembic Env | `alembic/env.py` | 85 |
| Alembic Template | `alembic/script.py.mako` | 25 |
| Migrations | `alembic/versions/001_initial_schema.py` | 300+ |
| Documentation | `DATABASE-SETUP.md` | (this file) |
| **Total** | **8 files** | **1,000+** |

---

## Running Migrations

### Prerequisites

```bash
# 1. Ensure PostgreSQL is running
psql -U postgres -h localhost

# 2. Create database (if not exists)
createdb phase_v_tasks

# 3. Set environment variables
export DATABASE_URL="postgresql://postgres:password@localhost:5432/phase_v_tasks"
```

### Initialize Alembic (One-time)

```bash
cd services/task-service

# Already done - Alembic structure created
# Files present: alembic.ini, alembic/env.py, alembic/script.py.mako
```

### Run Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply specific migration
alembic upgrade 001_initial

# View current schema version
alembic current

# Show migration history
alembic history
```

### Create New Migration

After modifying models in `src/models/database.py`:

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Add description to Task"

# Review generated migration in alembic/versions/
# Manually verify the migration is correct

# Apply migration
alembic upgrade head
```

### Rollback

```bash
# Rollback to previous version
alembic downgrade -1

# Rollback to specific version
alembic downgrade 001_initial

# Rollback to before first migration (empty database)
alembic downgrade base
```

---

## ORM Models (SQLAlchemy)

All models are defined in `src/models/database.py` with:

### Task Model

```python
class Task(Base):
    __tablename__ = 'task'

    id: str
    user_id: str
    title: str
    description: Optional[str]
    due_date: Optional[datetime]
    priority: TaskPriorityEnum
    status: TaskStatusEnum
    created_at: datetime
    updated_at: datetime

    # Relationships
    reminders: List[Reminder]
    events: List[TaskEvent]
    tags: List[Tag]
```

### Relationships in ORM

```python
# Access task reminders
task.reminders  # Returns list of Reminder objects

# Access task audit trail
task.events     # Returns list of TaskEvent objects

# Access task tags
task.tags       # Returns list of Tag objects

# Cascade operations
# Deleting task automatically deletes reminders and events
session.delete(task)
session.commit()  # Reminders and events also deleted
```

---

## Database Session Management

### In FastAPI Routes

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from src.database import get_db

@app.get("/tasks")
def list_tasks(db: Session = Depends(get_db)):
    """Get all tasks for current user"""
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    return tasks  # Session auto-closes after request

@app.post("/tasks")
def create_task(task_data: TaskCreateRequest, db: Session = Depends(get_db)):
    """Create new task"""
    task = Task(
        id=str(uuid4()),
        user_id=user_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=TaskStatusEnum.New,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
```

### Outside FastAPI Routes

```python
from src.database import Database

# Context manager approach
with Database() as db:
    tasks = db.query(Task).all()
    # Auto-commits on success, rolls back on exception

# Manual approach
db = Database.create_session()
try:
    tasks = db.query(Task).all()
    db.commit()
finally:
    db.close()
```

---

## Query Examples

### Find All Tasks for User

```python
from sqlalchemy import and_

user_id = "user-123"
tasks = db.query(Task)\
    .filter(Task.user_id == user_id)\
    .order_by(Task.created_at.desc())\
    .all()
```

### Find Tasks Due This Week

```python
from datetime import datetime, timedelta

next_week = datetime.utcnow() + timedelta(days=7)
due_soon = db.query(Task)\
    .filter(and_(
        Task.user_id == user_id,
        Task.due_date.isnot(None),
        Task.due_date <= next_week,
        Task.status != TaskStatusEnum.Complete
    ))\
    .order_by(Task.due_date)\
    .all()
```

### Find Pending Reminders

```python
reminders = db.query(Reminder)\
    .filter(Reminder.status == ReminderStatusEnum.Pending)\
    .order_by(Reminder.reminder_time)\
    .all()
```

### Get Audit Trail for Task

```python
events = db.query(TaskEvent)\
    .filter(TaskEvent.task_id == task_id)\
    .order_by(TaskEvent.created_at.desc())\
    .all()

# Process events
for event in events:
    print(f"{event.event_type}: {event.old_values} → {event.new_values}")
```

### Find Tasks with Specific Tag

```python
tasks_with_urgent = db.query(Task)\
    .join(task_tag_association)\
    .join(Tag)\
    .filter(and_(
        Tag.user_id == user_id,
        Tag.name == "urgent"
    ))\
    .all()
```

---

## Performance Considerations

### Indexing Strategy

**Indexes Created**:
- Single-column indexes on frequently filtered fields (user_id, status, created_at)
- Composite indexes on common query combinations (user_id, status)
- Foreign key indexes automatically by database

**Query Patterns**:
1. List tasks by user → idx_task_user_id
2. Filter by status → idx_task_status
3. List pending reminders → idx_reminder_user_status
4. Audit trail lookup → idx_task_event_task_id, idx_task_event_created_at

### N+1 Query Prevention

```python
# BAD: N+1 query problem
tasks = db.query(Task).all()
for task in tasks:
    print(task.reminders)  # Each iteration: 1 query per task

# GOOD: Use eager loading
from sqlalchemy.orm import joinedload

tasks = db.query(Task)\
    .options(joinedload(Task.reminders))\
    .all()  # Single query with LEFT JOIN
```

### Connection Pool

- NullPool mode: No pooling (suitable for containerized services with Dapr)
- Each request gets fresh connection, released after request completes
- Connection timeout: 10 seconds

---

## Data Migration Guide

### Exporting Data

```sql
-- Export task data
COPY (SELECT * FROM task) TO '/tmp/task_backup.csv' WITH CSV HEADER;

-- Export with timestamp
COPY (
    SELECT id, user_id, title, priority, status, created_at
    FROM task
    WHERE created_at > '2025-01-01'
) TO '/tmp/tasks_jan2025.csv' WITH CSV HEADER;
```

### Importing Data

```sql
-- Import task data
COPY task(id, user_id, title, priority, status, created_at, updated_at)
FROM '/tmp/task_backup.csv'
WITH CSV HEADER;

-- Verify
SELECT COUNT(*) FROM task;
```

---

## Maintenance Tasks

### Vacuum and Analyze

```sql
-- Remove dead tuples and update statistics
VACUUM ANALYZE task;
VACUUM ANALYZE reminder;
VACUUM ANALYZE task_event;
```

### Monitor Table Size

```sql
-- Show table sizes
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Partition TaskEvent (Optional, for Scale)

```sql
-- For very large audit trails, partition by month
CREATE TABLE task_event_2025_01 PARTITION OF task_event
FOR VALUES FROM ('2025-01-01') TO ('2025-02-01');

CREATE TABLE task_event_2025_02 PARTITION OF task_event
FOR VALUES FROM ('2025-02-01') TO ('2025-03-01');
```

---

## Troubleshooting

### Migration Fails

```bash
# Check current schema version
alembic current

# Show current migrations
alembic history

# Manually fix database (be careful!)
psql phase_v_tasks
> SELECT * FROM alembic_version;
> UPDATE alembic_version SET version_num='001_initial' WHERE version_num IS NULL;
```

### Connection Errors

```bash
# Test PostgreSQL connection
psql postgresql://user:password@localhost:5432/phase_v_tasks

# Check environment variables
echo $DATABASE_URL

# Verify PostgreSQL is running
pg_isready -h localhost -p 5432
```

### Unique Constraint Violations

```sql
-- Check duplicate task IDs
SELECT id, COUNT(*)
FROM task
GROUP BY id
HAVING COUNT(*) > 1;

-- Find duplicate user,tag_name combinations
SELECT user_id, name, COUNT(*)
FROM tag
GROUP BY user_id, name
HAVING COUNT(*) > 1;
```

---

## Schema Diagram (Text)

```
┌─────────────────────────────────────────────────────────────────┐
│                      TASK SERVICE DATABASE                      │
│                      (PostgreSQL 14+)                           │
└─────────────────────────────────────────────────────────────────┘

TASK (Core Entity)
├─ PK: id
├─ FK: user_id → Auth System
├─ Status: New | In Progress | Complete | Archived
├─ Priority: Low | Medium | High
├─ Indexes: user_id, status, priority, user_status, created_at
└─ Cascade: → Reminder, TaskEvent, task_tag

REMINDER (Scheduled Notifications)
├─ PK: id
├─ FK: task_id → Task (CASCADE)
├─ FK: recurrence_rule_id → RecurrenceRule
├─ Status: Pending | Sent | Dismissed
├─ Indexes: task_id, user_id, user_status
└─ Cascade: None (parent: Task)

RECURRENCE_RULE (Repeat Patterns)
├─ PK: id
├─ Frequency: Daily | Weekly | Bi-Weekly | Monthly
├─ Interval: Integer (1-365)
├─ days_of_week: Bitmask (0-127)
├─ end_date: Nullable (infinite if null)
└─ Indexes: user_id, frequency

TASK_EVENT (Append-Only Audit Trail)
├─ PK: id
├─ FK: task_id → Task (SET NULL on delete)
├─ Type: Created | Updated | Completed | Archived | Deleted | ...
├─ Fields: old_values, new_values, changes (JSON)
├─ Source: API | Scheduled | System | Webhook
├─ IP & UserAgent for compliance
├─ Indexes: task_id, user_id, created_at, user_created
└─ Cascade: None (immutable)

TAG (User-Defined Categories)
├─ PK: id
├─ Unique: (user_id, name)
├─ Color: Hex string #RRGGBB
├─ Indexes: user_id, name, user_name
└─ Cascade: → task_tag

TASK_TAG (Many-to-Many Association)
├─ PK: (task_id, tag_id)
├─ FK: task_id → Task (CASCADE)
├─ FK: tag_id → Tag (CASCADE)
├─ created_at: Association timestamp
└─ Indexes: task_id, tag_id
```

---

## Enum Reference

### TaskStatusEnum
- `New` (default): Newly created task
- `In Progress`: Currently being worked on
- `Complete`: Finished
- `Archived`: Hidden from active list

### TaskPriorityEnum
- `Low`: Can wait
- `Medium` (default): Normal priority
- `High`: Urgent

### ReminderStatusEnum
- `Pending` (default): Not yet sent
- `Sent`: Delivered to user
- `Dismissed`: User dismissed

### RecurrenceFrequencyEnum
- `Daily`: Every day
- `Weekly`: Every week
- `BiWeekly`: Every 2 weeks
- `Monthly`: Every month

### TaskEventTypeEnum
- `Created`: Initial creation
- `Updated`: Properties modified
- `Completed`: Marked as done
- `Archived`: Archived
- `Deleted`: Deleted (historical event)
- `ReminderSet`: Reminder configured
- `ReminderSent`: Reminder delivered
- `TagAdded`: Tag applied
- `TagRemoved`: Tag removed

---

## Next Steps (Phase 2 - T015-T019)

After T010-T014 complete, implement:

1. **T015-T018**: Event-Driven Architecture
   - Initialize Dapr Pub/Sub for Kafka
   - Define event schemas and serialization
   - Implement Dapr State management
   - Create event publishing from Task Service

2. **T019**: Create comprehensive tests
   - Integration tests with database
   - Event publishing/subscription tests
   - Audit trail validation tests

---

## Git Commit

All T010-T014 changes committed with:

```
[T010-T014] Initialize database schema and Alembic migrations

Database Models (src/models/database.py):
- Create Task ORM model with status/priority enums
- Create Reminder model with recurrence support
- Create RecurrenceRule for recurring reminders
- Create TaskEvent append-only audit trail
- Create Tag model for categorization
- Define task_tag many-to-many association
- Add comprehensive indexes for query performance

Alembic Migration Framework:
- Create alembic.ini configuration
- Create alembic/env.py for migration execution
- Create alembic/script.py.mako template
- Generate initial migration: 001_initial_schema.py
  * Creates all 6 tables with enums
  * Defines foreign keys with cascade rules
  * Creates composite and single-column indexes
  * Sets up unique constraints

Session Management (src/database.py):
- Create SQLAlchemy engine with NullPool
- Implement SessionLocal factory
- Create get_db() dependency for FastAPI
- Implement Database context manager
- Add init_db() and close_db() lifecycle hooks

Integration:
- Update src/main.py to initialize database on startup
- Update src/main.py to close database on shutdown
- Export all models from src/models/__init__.py

Schema Features:
- 6 tables: task, reminder, recurrence_rule, task_event, tag, task_tag
- User-scoped data (multi-tenancy via user_id)
- Append-only audit trail for compliance
- Cascade deletes to maintain referential integrity
- Composite indexes for common query patterns
- Enum types for state management

Phase 2 Foundation - Database layer complete.
Ready for event infrastructure (T015-T019) and API endpoints.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Haiku 4.5 <noreply@anthropic.com>
```

---

*Generated: 2025-12-29*
*Tasks: T010, T011, T012, T013, T014*
*Phase: Phase 2 Foundation (Database & Persistence)*
*Status: Complete*
