# Phase V Event Schemas

**Document**: Event Schema Reference and Versioning Strategy
**Version**: 1.0.0
**Last Updated**: 2025-12-29

## Overview

Phase V uses a schema-driven event architecture with JSON Schema (draft-07) for validation. All events follow a common envelope structure that includes versioning, tracing, and metadata, with event-specific payloads for the actual event data.

### Design Principles

- **Schema Versioning**: Semantic versioning (SemVer) for schema evolution
- **Backward Compatibility**: Minor versions must be backward compatible
- **Strict Validation**: `additionalProperties: false` prevents schema drift
- **Distributed Tracing**: Built-in correlation and causation IDs for event chains
- **Audit Trail**: All events are immutable and retained for compliance

## Event Envelope Structure

All Phase V events follow the base envelope schema: `event-envelope.schema.json`

### Envelope Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `event_id` | UUID v4 string | Yes | Unique event identifier |
| `event_type` | enum | Yes | Type of event (task.*, reminder.*, tag.*, audit.log) |
| `version` | semver string | Yes | Event schema version (e.g., "1.0", "1.1.0") |
| `timestamp` | ISO 8601 | Yes | When event occurred |
| `source_service` | enum | Yes | Service that originated event (task-service, notification-service, audit-service) |
| `aggregate_id` | UUID v4 string | Yes | ID of affected aggregate (task_id, reminder_id, etc.) |
| `aggregate_type` | enum | No | Type of aggregate (task, reminder, tag, user) |
| `user_id` | string | Yes | User who triggered the event |
| `correlation_id` | string or null | No | Trace ID for distributed tracing |
| `causation_id` | string or null | No | ID of event that caused this event (for event chains) |
| `data` | object | Yes | Event-specific payload |
| `metadata` | object | No | Additional metadata (ip_address, user_agent, request_id) |

### Example Event Envelope

```json
{
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_type": "task.created",
  "version": "1.0",
  "timestamp": "2025-12-29T10:00:00Z",
  "source_service": "task-service",
  "aggregate_id": "550e8400-e29b-41d4-a716-446655440001",
  "aggregate_type": "task",
  "user_id": "user123",
  "correlation_id": "corr-id-12345",
  "causation_id": null,
  "data": {
    "task_id": "550e8400-e29b-41d4-a716-446655440001",
    "title": "Complete project milestone",
    "priority": "high"
  },
  "metadata": {
    "ip_address": "192.168.1.100",
    "user_agent": "Mozilla/5.0...",
    "request_id": "req-id-456"
  }
}
```

## Event Types and Payloads

### Task Events

#### task.created - Task Created Event

**Schema**: `task-created.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `title` | string (1-500) | Yes | Task title |
| `description` | string or null | No | Task description (max 5000 chars) |
| `priority` | enum | Yes | low, medium, high, urgent |
| `due_date` | ISO 8601 or null | No | Due date |
| `status` | enum | Yes | open, in_progress, completed, archived |
| `assigned_to` | string or null | No | User assigned to task |

**Usage**: Triggered when a user creates a new task via API or UI.

#### task.updated - Task Updated Event

**Schema**: `task-updated.schema.json`
**Source**: task-service
**Partition Key**: `task_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `updated_fields` | object | Yes | Map of field names to new values |
| `previous_values` | object or null | No | Previous values for audit trail |

**Example**:

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440001",
  "updated_fields": {
    "status": "in_progress",
    "assigned_to": "user456"
  },
  "previous_values": {
    "status": "open",
    "assigned_to": null
  }
}
```

#### task.completed - Task Completed Event

**Schema**: `task-completed.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `completed_at` | ISO 8601 | Yes | Completion timestamp |
| `completion_notes` | string or null | No | Optional notes (max 1000 chars) |

#### task.archived - Task Archived Event

**Schema**: `task-archived.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `archived_at` | ISO 8601 | Yes | Archive timestamp |
| `reason` | string or null | No | Reason for archiving |

#### task.deleted - Task Deleted Event

**Schema**: `task-deleted.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `deleted_at` | ISO 8601 | Yes | Deletion timestamp |
| `reason` | string or null | No | Reason for deletion |
| `archived_state` | object or null | No | Snapshot of task state for recovery |

### Reminder Events

#### reminder.created - Reminder Created Event

**Schema**: `reminder-created.schema.json`
**Source**: notification-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `reminder_id` | UUID v4 | Yes | Reminder identifier |
| `task_id` | UUID v4 | Yes | Associated task |
| `remind_at` | ISO 8601 | Yes | Reminder trigger time |
| `channel` | enum | Yes | email, push, sms, in_app |
| `message` | string or null | No | Custom reminder message |
| `recurrence` | object or null | No | Recurrence rule if applicable |

#### reminder.sent - Reminder Sent Event

**Schema**: `reminder-sent.schema.json`
**Source**: notification-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `reminder_id` | UUID v4 | Yes | Reminder identifier |
| `task_id` | UUID v4 | Yes | Associated task |
| `channel` | enum | Yes | Channel used (email, push, sms, in_app) |
| `sent_at` | ISO 8601 | Yes | Send timestamp |
| `recipient` | string | Yes | Recipient address/identifier |
| `delivery_status` | enum | Yes | pending, sent, failed |

#### reminder.dismissed - Reminder Dismissed Event

**Schema**: `reminder-dismissed.schema.json`
**Source**: notification-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `reminder_id` | UUID v4 | Yes | Reminder identifier |
| `task_id` | UUID v4 | Yes | Associated task |
| `dismissed_at` | ISO 8601 | Yes | Dismissal timestamp |
| `action` | enum | Yes | snooze, dismiss, complete_task |
| `snooze_until` | ISO 8601 or null | No | Snooze duration if applicable |

### Tag Events

#### tag.created - Tag Created Event

**Schema**: `tag-created.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `tag_id` | UUID v4 | Yes | Tag identifier |
| `name` | string (1-100) | Yes | Tag name |
| `color` | hex color or null | No | Color code (#RRGGBB) |
| `description` | string or null | No | Tag description (max 500 chars) |

#### tag.deleted - Tag Deleted Event

**Schema**: `tag-deleted.schema.json`
**Source**: task-service
**Partition Key**: `user_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `tag_id` | UUID v4 | Yes | Tag identifier |
| `name` | string (1-100) | Yes | Tag name |
| `deleted_at` | ISO 8601 | Yes | Deletion timestamp |
| `affected_tasks_count` | integer | Yes | Number of affected tasks |

#### task.tagged - Task Tagged Event

**Schema**: `task-tagged.schema.json`
**Source**: task-service
**Partition Key**: `task_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `tag_id` | UUID v4 | Yes | Tag identifier |
| `tag_name` | string (1-100) | Yes | Tag name (for reference) |
| `applied_at` | ISO 8601 | Yes | Application timestamp |

#### task.untagged - Task Untagged Event

**Schema**: `task-untagged.schema.json`
**Source**: task-service
**Partition Key**: `task_id`

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_id` | UUID v4 | Yes | Task identifier |
| `tag_id` | UUID v4 | Yes | Tag identifier |
| `tag_name` | string (1-100) | Yes | Tag name (for reference) |
| `removed_at` | ISO 8601 | Yes | Removal timestamp |

### Audit Events

#### audit.log - Audit Log Event

**Schema**: `audit-log.schema.json`
**Source**: audit-service
**Partition Key**: `user_id`
**Retention**: 365 days (compliance)

**Payload Fields**:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `action` | enum | Yes | create, read, update, delete, export, access, permission_change |
| `resource_type` | enum | Yes | task, reminder, tag, user, system |
| `resource_id` | string | Yes | Affected resource identifier |
| `status` | enum | Yes | success, failure, warning |
| `details` | object or null | No | Action-specific details |
| `error_message` | string or null | No | Error message if failed |
| `target_user` | string or null | No | User affected by action |
| `ip_address` | string or null | No | Source IP address |
| `session_id` | string or null | No | Session identifier |

## Schema Versioning Strategy

### Version Format

Schema versions follow Semantic Versioning: `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking schema changes (incompatible with previous versions)
- **MINOR**: Backward-compatible additions (e.g., new optional fields)
- **PATCH**: Non-breaking fixes (e.g., pattern corrections)

### Compatibility Rules

1. **Within Major Version**: Consumers must handle unknown fields gracefully
2. **Field Removal**: Requires MAJOR version bump
3. **Required Field Addition**: Requires MAJOR version bump (unless field has default)
4. **Optional Field Addition**: MINOR version bump
5. **Type Changes**: Requires MAJOR version bump

### Schema Evolution Example

**Version 1.0**: Initial schema
```json
{
  "task_id": "string (UUID)",
  "title": "string (1-500)",
  "priority": "enum"
}
```

**Version 1.1**: Backward-compatible addition (MINOR)
```json
{
  "task_id": "string (UUID)",
  "title": "string (1-500)",
  "priority": "enum",
  "estimated_hours": "number (optional)"  // New field
}
```

**Version 2.0**: Breaking change (MAJOR)
```json
{
  "task_id": "string (UUID)",
  "title": "string (1-500)",
  "priority": "string instead of enum"  // Changed type
}
```

## Validation

### Using EventSerializer

```python
from src.events import get_event_serializer

serializer = get_event_serializer()

# Validate event dictionary
event_dict = {
    "event_id": "550e8400-e29b-41d4-a716-446655440000",
    "event_type": "task.created",
    "version": "1.0",
    # ... other fields
}

if serializer.validate(event_dict):
    print("Event is valid")
else:
    errors = serializer.get_validation_errors(event_dict)
    for error in errors:
        print(f"Validation error: {error}")
```

### Serialization

```python
from src.dapr.pubsub import Event, EventType, Topic

# Create event
event = Event(
    event_type=EventType.TASK_CREATED,
    aggregate_id="task-123",
    user_id="user456",
    data={
        "task_id": "task-123",
        "title": "New task",
        "priority": "high"
    }
)

# Serialize to JSON
serializer = get_event_serializer()
json_str = serializer.serialize(event)

# Deserialize from JSON
event_recovered = serializer.deserialize(json_str)
```

### Batch Processing

```python
# Deserialize JSONL (one JSON object per line)
json_lines = """
{"event_id": "...", "event_type": "task.created", ...}
{"event_id": "...", "event_type": "task.updated", ...}
"""

events = serializer.deserialize_batch(json_lines)
```

## Integration with Dapr

### Publishing Events with Validation

```python
from src.dapr.pubsub import get_pubsub_client, Event, EventType, Topic
from src.events import get_event_serializer

pubsub = get_pubsub_client()
serializer = get_event_serializer()

# Create and validate event
event = Event(
    event_type=EventType.TASK_CREATED,
    aggregate_id="task-123",
    user_id="user456",
    data={"task_id": "task-123", "title": "New task"}
)

# Validate before publishing
if serializer.validate(event.to_dict()):
    # Publish to Kafka via Dapr
    await pubsub.publish(Topic.TASK_EVENTS, event)
else:
    errors = serializer.get_validation_errors(event.to_dict())
    # Handle validation errors
```

### Consuming Events with Validation

```python
# In Dapr subscription handler
@app.post("/subscribe/task-events")
async def handle_task_event(request: Request):
    event_json = await request.json()

    serializer = get_event_serializer()
    try:
        event = serializer.deserialize(json.dumps(event_json))
        # Process event
    except ValueError as e:
        # Log validation error
        logger.error(f"Invalid event received: {e}")
        return {"status": "fail"}
```

## Best Practices

### When Creating Events

1. ✅ Always set `correlation_id` for tracing
2. ✅ Set `causation_id` if event is triggered by another event
3. ✅ Include all required fields in `data` payload
4. ✅ Use appropriate `version` field (default to current schema version)
5. ✅ Include relevant `metadata` (ip_address, user_agent for audit)

### When Consuming Events

1. ✅ Deserialize events and validate against schema
2. ✅ Log validation errors but don't fail hard (log, then skip or retry)
3. ✅ Use `correlation_id` and `causation_id` for tracing and ordering
4. ✅ Handle unknown fields gracefully (use `additionalProperties: false` to catch schema drift)
5. ✅ Implement idempotent handlers using `event_id` as deduplication key

### For Schema Evolution

1. ✅ Use MINOR version for backward-compatible changes
2. ✅ Always test with old event versions when adding fields
3. ✅ Document migration path in commit message
4. ✅ Coordinate with consumers before MAJOR version changes
5. ✅ Keep old schemas in repository for reference

## Schema Compliance Checklist

- [ ] All required envelope fields present
- [ ] Event type matches enumerated values in `event-envelope.schema.json`
- [ ] Version follows semver format
- [ ] Timestamp is ISO 8601 format
- [ ] UUIDs match v4 pattern (^[a-f0-9-]{36}$)
- [ ] Payload fields match event-specific schema
- [ ] No additional properties (schema validation enforces this)
- [ ] user_id format is valid (alphanumeric, dash, underscore)
- [ ] All string fields respect max length constraints
- [ ] Enums match allowed values

## Monitoring and Observability

### Schema Validation Metrics

Track validation failures per event type:

```
phase_v:event:validation:failures{event_type="task.created"} = 5
phase_v:event:validation:success{event_type="task.created"} = 1000
```

### Debugging

Enable debug logging to see validation details:

```python
logging.getLogger("src.events.serializer").setLevel(logging.DEBUG)
```

### Common Issues

| Issue | Cause | Resolution |
|-------|-------|-----------|
| "UUID pattern validation failed" | Invalid event_id format | Use `str(uuid.uuid4())` for generation |
| "Enum value not allowed" | Event type not in enumeration | Check event type spelling in envelope |
| "Required field missing" | Missing data in payload | Add field to event data dict |
| "String exceeds maxLength" | Field value too long | Truncate or validate input length |

## References

- [JSON Schema Draft 7](https://json-schema.org/draft-07/json-schema-core.html)
- [Semantic Versioning](https://semver.org/)
- [Event Sourcing Pattern](https://martinfowler.com/eaaDev/EventSourcing.html)
- [Kafka Partitioning Strategy](../kafka/TOPICS-GUIDE.md)
- [Dapr Pub/Sub](./../../DAPR-SETUP.md)
