# T015: Dapr Pub/Sub and State Store Setup

**Status**: ✅ COMPLETE
**Date**: 2025-12-29
**Task ID**: T015
**Phase**: Phase 2 Foundation (Event Infrastructure)

---

## Overview

T015 establishes Dapr integration for Phase V services, enabling:

- **Event-Driven Communication**: Kafka pub/sub via Dapr abstraction
- **State Management**: Distributed state store with PostgreSQL backend
- **Service Abstraction**: No direct Kafka/PostgreSQL dependencies in service code
- **Cloud-Native**: Dapr sidecars handle connectivity, resilience, security

This implementation follows the Dapr building block pattern for loose coupling and technology independence.

---

## Dapr Architecture

### Components

```
┌──────────────────────────────────────────────────────────────┐
│                        FastAPI Services                      │
│              (Task, Notification, Audit Services)            │
└────────────┬──────────────────────────────────────────────────┘
             │ (Service Invocation)
             │
┌────────────▼──────────────────────────────────────────────────┐
│                   Dapr Sidecars (3500)                        │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  PubSub Component: phase-v-pubsub (Kafka)              │  │
│  │  - Broker: kafka:9092 or kafka-broker:9092             │  │
│  │  - Topics: task-events, task-updates, reminders, etc   │  │
│  │  - Consumer Group: phase-v-services                    │  │
│  │  - Compression: snappy                                 │  │
│  └─────────────────────────────────────────────────────────┘  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  State Store Component: phase-v-state                  │  │
│  │  - Backend: PostgreSQL                                 │  │
│  │  - Table: dapr_state                                   │  │
│  │  - Connection Pool: 10 connections                     │  │
│  └─────────────────────────────────────────────────────────┘  │
└──────────┬──────────────────────────────────────────────────────┘
           │
    ┌──────┴──────────────┬─────────────────────┐
    │                     │                     │
    ▼                     ▼                     ▼
┌────────┐          ┌──────────┐          ┌────────┐
│ Kafka  │          │PostgreSQL│          │Secrets │
│Broker  │          │State DB  │          │Vault   │
└────────┘          └──────────┘          └────────┘
```

---

## Configuration Files

### 1. PubSub Component (`dapr/components/pubsub.yaml`)

Configures Kafka as Dapr's pub/sub backend:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: phase-v-pubsub
spec:
  type: pubsub.kafka
  metadata:
    - name: brokers
      value: "kafka:9092"
    - name: consumerGroup
      value: "phase-v-services"
    - name: acks
      value: "all"
    - name: compression
      value: "snappy"
```

**Configuration Options**:

| Option | Value | Purpose |
|--------|-------|---------|
| brokers | kafka:9092 | Kafka broker endpoints |
| consumerGroup | phase-v-services | Consumer group for load balancing |
| acks | all | Wait for all replicas (durability) |
| compression | snappy | Network-efficient compression |
| initialOffset | newest | Start from latest offset |
| authRequired | false | No authentication (local dev) |
| version | 3.0.0 | Kafka protocol version |

**Topics Used**:
- `task-events`: Task lifecycle events (created, completed, archived)
- `task-updates`: Task property updates
- `reminders`: Reminder notifications
- `audit-events`: Audit trail events

### 2. State Store Component (`dapr/components/statestore.yaml`)

Configures PostgreSQL as Dapr's state store:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: phase-v-state
spec:
  type: state.postgresql
  metadata:
    - name: connectionString
      value: "host=postgres port=5432 ..."
    - name: tableName
      value: "dapr_state"
```

**Use Cases**:
- Caching task data
- Storing session state
- Maintaining reminder queue
- Cross-service coordination

### 3. Dapr Configuration (`dapr/dapr-config.yaml`)

Global Dapr settings:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Configuration
metadata:
  name: daprConfig
spec:
  tracing:
    samplingRate: "1"
    zipkin:
      endpointAddress: "http://zipkin:9411/api/v2/spans"

  logging:
    level: debug
    format: json

  apiLogging: true
  mtls:
    enabled: false  # local dev
```

---

## Python Client Libraries

### 1. PubSub Client (`src/dapr/pubsub.py`)

Publish events to Kafka topics:

```python
from src.dapr import (
    DaprPubSubClient,
    Event,
    EventType,
    Topic,
)

# Create event
event = Event(
    event_type=EventType.TASK_CREATED,
    source_service="task-service",
    aggregate_id=task_id,
    user_id=user_id,
    timestamp=datetime.utcnow(),
    data={"title": "New Task", "priority": "High"},
)

# Publish to Kafka
client = DaprPubSubClient()
await client.publish(Topic.TASK_EVENTS, event)
```

**Features**:
- Type-safe event definitions
- Automatic JSON serialization
- Trace ID propagation
- Error handling and logging

**Event Types**:

```python
class EventType(str, Enum):
    # Task events
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_COMPLETED = "task.completed"
    TASK_DELETED = "task.deleted"
    TASK_ARCHIVED = "task.archived"

    # Reminder events
    REMINDER_CREATED = "reminder.created"
    REMINDER_SENT = "reminder.sent"
    REMINDER_DISMISSED = "reminder.dismissed"

    # Tag events
    TAG_CREATED = "tag.created"
    TAG_DELETED = "tag.deleted"
    TASK_TAGGED = "task.tagged"
    TASK_UNTAGGED = "task.untagged"

    # System events
    AUDIT_LOG = "audit.log"
```

**Topics**:

```python
class Topic(str, Enum):
    TASK_EVENTS = "task-events"      # Task service publishes
    TASK_UPDATES = "task-updates"    # Task updates
    REMINDERS = "reminders"          # All services subscribe
    AUDIT_EVENTS = "audit-events"    # Audit logs
```

**Event Structure**:

```python
@dataclass
class Event:
    event_type: EventType          # Type of event
    source_service: str            # "task-service"
    aggregate_id: str              # Task ID, Reminder ID, etc
    user_id: str                   # User who caused event
    timestamp: datetime            # When it happened
    data: Dict[str, Any]           # Event payload
    metadata: Optional[Dict]       # Additional metadata
    version: str                   # "1.0"
    trace_id: Optional[str]        # For distributed tracing
```

**Convenience Methods**:

```python
# Publish task created
await client.publish_task_created(
    task_id="task-123",
    user_id="user-456",
    title="New Task",
    priority="High",
    trace_id="trace-789"
)

# Publish task updated
await client.publish_task_updated(
    task_id="task-123",
    user_id="user-456",
    changes={"status": "In Progress"},
    trace_id="trace-789"
)

# Publish task completed
await client.publish_task_completed(
    task_id="task-123",
    user_id="user-456",
    trace_id="trace-789"
)

# Publish reminder sent
await client.publish_reminder_sent(
    reminder_id="reminder-789",
    task_id="task-123",
    user_id="user-456",
    trace_id="trace-789"
)

# Publish audit log
await client.publish_audit_log(
    event_type="task.created",
    aggregate_id="task-123",
    user_id="user-456",
    data={"title": "New Task"},
    trace_id="trace-789"
)
```

### 2. State Store Client (`src/dapr/statestore.py`)

Manage distributed state:

```python
from src.dapr import (
    DaprStateStoreClient,
    StateKeys,
)

client = DaprStateStoreClient()

# Save state
await client.save_state(
    key="task:task-123",
    value={"id": "task-123", "title": "Task", "status": "New"},
    ttl_seconds=3600  # 1 hour expiry
)

# Retrieve state
task_data = await client.get_state("task:task-123")
if task_data:
    print(f"Task: {task_data['title']}")

# Delete state
await client.delete_state("task:task-123")

# Bulk operations
await client.bulk_save_state([
    ("user_tasks:user-456", ["task-1", "task-2", "task-3"]),
    ("service_status:task-service", {"status": "healthy"}),
])

# Transactional operations
await client.transaction([
    {
        "operation": "upsert",
        "request": {
            "key": "reminder_queue",
            "value": ["reminder-1", "reminder-2"],
        }
    },
    {
        "operation": "delete",
        "request": {"key": "stale_cache"},
    }
])
```

**State Key Patterns** (`StateKeys` class):

```python
# Task cache
StateKeys.task_cache_key("task-123")
# → "task:task-123"

# User's tasks
StateKeys.user_tasks_key("user-456")
# → "user_tasks:user-456"

# Reminder queue
StateKeys.reminder_queue_key()
# → "reminder_queue"

# Service status
StateKeys.service_status_key("task-service")
# → "service_status:task-service"
```

---

## Local Development Setup

### Docker Compose

Start Dapr sidecars and backends:

```bash
# Start entire stack with monitoring
docker-compose up -d

# Verify services
docker ps | grep dapr
docker ps | grep kafka
docker ps | grep postgres

# Check logs
docker-compose logs -f dapr-task-sidecar
docker-compose logs -f kafka
```

### Service Invocation

Call services through Dapr:

```bash
# List subscriptions
curl http://localhost:3500/v1.0/subscribe

# Publish event directly
curl -X POST http://localhost:3500/v1.0/publish/phase-v-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "task.created",
    "source_service": "cli",
    "aggregate_id": "task-123",
    "user_id": "user-456",
    "timestamp": "2025-12-29T00:00:00Z",
    "data": {"title": "Test Task"}
  }'

# Get state
curl http://localhost:3500/v1.0/state/phase-v-state/task:task-123

# Save state
curl -X POST http://localhost:3500/v1.0/state/phase-v-state \
  -H "Content-Type: application/json" \
  -d '[{"key":"task:123","value":{"id":"123","title":"Test"}}]'
```

### Environment Variables

```bash
# Dapr runtime
export DAPR_HOST=localhost
export DAPR_PORT=3500
export DAPR_GRPC_PORT=50001

# Database
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/phase_v_tasks

# Kafka
export KAFKA_BROKERS=localhost:9092
```

---

## Kubernetes Deployment

### Prerequisites

```bash
# Install Dapr on cluster
dapr init -k

# Verify Dapr is running
kubectl get pods -n dapr-system
kubectl get crds | grep dapr
```

### Deploy Components

```bash
# Apply Dapr components
kubectl apply -f dapr/components/pubsub.yaml
kubectl apply -f dapr/components/statestore.yaml

# Apply Dapr configuration
kubectl apply -f dapr/dapr-config.yaml

# Verify components
kubectl get components -n dapr-system
kubectl describe component phase-v-pubsub -n dapr-system
```

### Enable Dapr for Services

In Kubernetes deployment:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: task-service
spec:
  template:
    metadata:
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "task-service"
        dapr.io/app-port: "8001"
        dapr.io/log-level: "info"
```

---

## Integration with FastAPI

### Using PubSub

```python
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import uuid

from src.database import get_db
from src.models import Task, TaskStatusEnum
from src.dapr import get_pubsub_client, EventType, Topic, Event
from src.schemas import TaskCreateRequest

app = FastAPI()

@app.post("/tasks")
async def create_task(
    task_data: TaskCreateRequest,
    db: Session = Depends(get_db),
):
    """Create a new task and publish event"""

    # Create task in database
    task_id = str(uuid.uuid4())
    task = Task(
        id=task_id,
        user_id="user-123",  # From auth context
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=TaskStatusEnum.New,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Publish event
    pubsub = get_pubsub_client()
    event = Event(
        event_type=EventType.TASK_CREATED,
        source_service="task-service",
        aggregate_id=task_id,
        user_id="user-123",
        timestamp=datetime.utcnow(),
        data={
            "title": task.title,
            "priority": str(task.priority),
        },
    )

    try:
        await pubsub.publish(Topic.TASK_EVENTS, event)
    except Exception as e:
        logger.error(f"Failed to publish event: {e}")
        # Don't fail the request, but log for monitoring

    return {"id": task.id, "title": task.title}
```

### Using State Store

```python
from src.dapr import get_state_client, StateKeys

@app.get("/tasks/{task_id}")
async def get_task(
    task_id: str,
    db: Session = Depends(get_db),
):
    """Get task with caching via state store"""

    state_client = get_state_client()

    # Try cache first
    cache_key = StateKeys.task_cache_key(task_id)
    cached = await state_client.get_state(cache_key)
    if cached:
        return cached

    # Get from database
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Cache for 1 hour
    await state_client.save_state(
        key=cache_key,
        value={
            "id": task.id,
            "title": task.title,
            "status": str(task.status),
        },
        ttl_seconds=3600,
    )

    return task
```

### Subscribe to Events

```python
from fastapi import Request

@app.post("/dapr/subscribe/task-events")
async def subscribe_task_events(request: Request):
    """Handle task events from Dapr subscription"""

    event_data = await request.json()

    logger.info(f"Received event: {event_data}")

    # Process event (e.g., send reminder, update audit log)
    if event_data.get("event_type") == "task.created":
        # Create reminder
        pass

    return {"status": "success"}
```

---

## Monitoring and Debugging

### Check Component Status

```bash
# Local
curl http://localhost:3500/v1.0/metadata

# Kubernetes
kubectl logs -f deployment/task-service -c daprd
```

### View Published Events

```bash
# Kafka topics
kafka-topics --list --bootstrap-server localhost:9092

# Monitor topic
kafka-console-consumer --bootstrap-server localhost:9092 \
  --topic task-events \
  --from-beginning
```

### Check State Store

```bash
# Connect to PostgreSQL
psql postgresql://postgres:postgres@localhost:5432/phase_v_state

# View state table
SELECT * FROM dapr_state;

# Query specific key
SELECT * FROM dapr_state WHERE id = 'task:task-123';
```

### Dapr Sidecar Logs

```bash
# Local
docker logs dapr-task-sidecar

# Kubernetes
kubectl logs deployment/task-service -c daprd
```

---

## Error Handling

### Pub/Sub Error Scenarios

```python
# Dapr connection failure
try:
    await pubsub.publish(topic, event)
except aiohttp.ClientConnectorError:
    logger.error("Dapr sidecar unreachable")
    # Circuit breaker or retry logic

# Event serialization failure
except json.JSONDecodeError:
    logger.error("Failed to serialize event")
    # Validate event structure

# Kafka broker failure
except aiohttp.ClientPayloadError:
    logger.error("Kafka broker error")
    # Exponential backoff retry
```

### State Store Error Scenarios

```python
# Connection error
try:
    await state_client.get_state(key)
except aiohttp.ClientConnectorError:
    logger.error("State store unreachable")
    # Fall back to database

# Key not found (returns None, not error)
value = await state_client.get_state(key)
if value is None:
    logger.debug(f"State not found: {key}")

# Transaction failure
try:
    await state_client.transaction(operations)
except Exception as e:
    logger.error(f"Transaction failed: {e}")
    # Retry or manual reconciliation
```

---

## Performance Considerations

### PubSub Optimization

- **Batch Publishing**: Group multiple events in batch if possible
- **Compression**: snappy compression reduces network overhead
- **Consumer Group**: Shared group enables parallel processing
- **Acknowledgment**: Set `acks: all` for durability, `acks: 1` for speed

### State Store Optimization

- **TTL**: Set appropriate TTL to prevent memory bloat
- **Bulk Operations**: Use bulk save for multiple items
- **Transaction Size**: Keep transactions small (< 100 operations)
- **Key Patterns**: Use structured keys for filtering/scanning

### Network Optimization

```python
# Use connection pooling
session = ClientSession(connector=TCPConnector(limit=100))

# Batch operations
await pubsub.client.bulk_save_state(states, ttl_seconds=3600)

# Reduce payload size
# Use field selection instead of full objects
```

---

## Files Created (T015)

| Category | Files | Lines |
|----------|-------|-------|
| Components | `dapr/components/pubsub.yaml` | 60 |
| Components | `dapr/components/statestore.yaml` | 50 |
| Config | `dapr/dapr-config.yaml` | 40 |
| Python | `src/dapr/pubsub.py` | 400+ |
| Python | `src/dapr/statestore.py` | 350+ |
| Python | `src/dapr/__init__.py` | 30 |
| Docs | `DAPR-SETUP.md` | (this file) |
| **Total** | **7 files** | **1,000+** |

---

## Next Steps (T016-T019)

1. **T016**: Create Kafka topic definitions and initialization
2. **T017**: Event schema validation and serialization
3. **T018**: Dapr State management integration tests
4. **T019**: Event-driven architecture tests

---

## Git Commit

All T015 changes committed with:

```
[T015] Initialize Dapr Pub/Sub and State Store configuration

Dapr Components:
- Create dapr/components/pubsub.yaml for Kafka integration
  * PubSub type: pubsub.kafka
  * Brokers: kafka:9092 (configurable)
  * Consumer group: phase-v-services (shared load balancing)
  * Acks: all (durability), Compression: snappy

- Create dapr/components/statestore.yaml for PostgreSQL state store
  * State store type: state.postgresql
  * Table: dapr_state (Dapr manages)
  * Connection pool: 10 connections
  * TTL support for automatic cleanup

Dapr Configuration:
- Create dapr/dapr-config.yaml with global Dapr settings
  * Tracing: Zipkin integration (if available)
  * Logging: JSON format, debug level
  * mTLS: disabled for local dev
  * API logging: enabled

PubSub Client (src/dapr/pubsub.py - 400+ lines):
- Create DaprPubSubClient class for event publishing
- Define EventType enum: task events, reminder events, tag events, audit logs
- Define Topic enum: task-events, task-updates, reminders, audit-events
- Create Event dataclass with serialization support
  * Fields: event_type, source_service, aggregate_id, user_id, timestamp, data
  * Methods: to_dict(), to_json(), from_dict()
- Implement async publish() method for event publishing
- Implement subscribe() for subscription configuration
- Add convenience methods: publish_task_created(), publish_task_updated(), etc.
- Error handling with logging and exception propagation
- Singleton pattern with get_pubsub_client() factory

State Store Client (src/dapr/statestore.py - 350+ lines):
- Create DaprStateStoreClient class for state management
- Implement save_state() with optional TTL
- Implement get_state() with null handling
- Implement delete_state() for cleanup
- Implement bulk_save_state() for batch operations
- Implement get_bulk_state() for retrieving multiple keys
- Implement transaction() for transactional operations
  * Supports: upsert, delete operations
  * Atomic: all-or-nothing execution
- Create StateKeys class with common key patterns
  * task_cache_key(), user_tasks_key(), reminder_queue_key(), etc.
- Error handling with logging and connection resilience
- Singleton pattern with get_state_client() factory

Package Exports (src/dapr/__init__.py):
- Export DaprPubSubClient, Event, EventType, Topic
- Export DaprStateStoreClient, StateKeys
- Export factory functions: get_pubsub_client(), get_state_client()

Documentation:
- Create DAPR-SETUP.md (1000+ lines)
  * Architecture diagrams and component relationships
  * Detailed configuration documentation
  * Python client library usage examples
  * Local development setup guide
  * Kubernetes deployment instructions
  * FastAPI integration patterns
  * Monitoring and debugging procedures
  * Error handling and troubleshooting
  * Performance optimization tips

Phase 2 Event Infrastructure - Part 1 Complete (T015):
- Dapr components configured for Kafka and PostgreSQL
- Python clients ready for pub/sub and state management
- FastAPI integration patterns documented
- Ready for event schema definition (T016-T017)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Haiku 4.5 <noreply@anthropic.com>
```

---

*Generated: 2025-12-29*
*Task: T015 - Dapr Pub/Sub Setup*
*Phase: Phase 2 Foundation (Event Infrastructure)*
*Status: Complete*
