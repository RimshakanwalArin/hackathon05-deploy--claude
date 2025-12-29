# Phase V State Management and Caching

**Document**: Dapr State Management Integration Guide
**Version**: 1.0.0
**Last Updated**: 2025-12-29

## Overview

Phase V uses Dapr's distributed state management with PostgreSQL backend for:
- **Task caching**: 1-hour TTL for frequently accessed tasks
- **Cache invalidation**: Event-driven updates via Kafka
- **State recovery**: Resilience patterns with fallback strategies
- **Consistency checking**: Cache-database synchronization

## Architecture

### State Management Layers

```
┌─────────────────────────────────────────┐
│  FastAPI Route Handlers                 │
├─────────────────────────────────────────┤
│  StateRecoveryManager (Resilience)      │  Get with fallback strategies
├─────────────────────────────────────────┤
│  CacheRefreshStrategy (TTL Management)  │  On-demand refresh
├─────────────────────────────────────────┤
│  CacheInvalidationStrategy (Events)     │  Event-driven updates
├─────────────────────────────────────────┤
│  TaskCacheRepository (1hr TTL)          │  High-level interface
├─────────────────────────────────────────┤
│  DaprStateStoreClient (HTTP API)        │  Dapr HTTP calls
├─────────────────────────────────────────┤
│  Dapr Sidecar                           │  Local sidecar process
├─────────────────────────────────────────┤
│  PostgreSQL State Store (dapr_state)    │  Persistent storage
└─────────────────────────────────────────┘
```

### Component Responsibilities

| Layer | Responsibility | TTL |
|-------|-----------------|-----|
| `TaskCacheRepository` | Task-specific caching, metrics | 1 hour (configurable) |
| `CacheInvalidationStrategy` | Event-driven cache updates | N/A |
| `CacheRefreshStrategy` | Stale cache detection & refresh | 5 min (configurable) |
| `StateRecoveryManager` | Multi-strategy retrieval & sync | N/A |
| `DaprStateStoreClient` | Low-level API calls | Per key |

## Caching Patterns

### 1. TaskCacheRepository - Basic Caching

#### Single Task Caching

```python
from src.dapr import get_task_cache_repository

cache = get_task_cache_repository()

# Cache a task (1 hour TTL)
task_data = {
    "id": "task-123",
    "title": "Complete milestone",
    "priority": "high",
}
await cache.cache_task("task-123", task_data)

# Retrieve from cache
cached_task = await cache.get_cached_task("task-123")
if cached_task:
    print(f"Cache hit: {cached_task['title']}")
else:
    print("Cache miss")

# Invalidate cache
await cache.invalidate_task_cache("task-123")
```

#### Bulk Operations

```python
# Cache multiple tasks
tasks_to_cache = {
    "task-1": {"id": "task-1", "title": "First task"},
    "task-2": {"id": "task-2", "title": "Second task"},
    "task-3": {"id": "task-3", "title": "Third task"},
}
await cache.bulk_cache_tasks(tasks_to_cache)

# Retrieve multiple tasks
task_ids = ["task-1", "task-2", "task-3"]
cached_tasks = await cache.get_bulk_cached_tasks(task_ids)
# Result: {"task-1": {...}, "task-2": {...}, "task-3": None}

# Get cache metrics
metrics = cache.get_metrics()
print(f"Hit rate: {metrics['hit_rate_percent']}%")  # 66.67%
```

#### Custom TTL

```python
# Short-lived cache (5 minutes)
await cache.cache_task("task-123", task_data, ttl_seconds=300)

# Long-lived cache (24 hours)
await cache.cache_user_tasks(user_id, task_ids, ttl_seconds=86400)
```

### 2. Cache Invalidation - Event-Driven Updates

#### Immediate Invalidation

```python
from src.dapr import get_invalidation_strategy
from src.dapr import Event, EventType

strategy = get_invalidation_strategy()

# When task.updated event received
event = Event(
    event_type=EventType.TASK_UPDATED,
    aggregate_id="task-123",
    user_id="user456",
    data={"task_id": "task-123", "updated_fields": {"status": "completed"}}
)

# Handle invalidation
await strategy.handle_event(event)
# → Immediately invalidates cache for task-123
```

#### Batch Event Processing

```python
events = [
    Event(event_type=EventType.TASK_UPDATED, ...),
    Event(event_type=EventType.TASK_COMPLETED, ...),
    Event(event_type=EventType.TASK_DELETED, ...),
]

results = await strategy.handle_batch_events(events)
# Results: {"event-id-1": True, "event-id-2": True, "event-id-3": False}
```

#### Invalidation Strategies

| Strategy | Trigger | Action | Use Case |
|----------|---------|--------|----------|
| `IMMEDIATE` | task.updated, task.completed, task.deleted | Delete from cache | Real-time consistency required |
| `WRITE_THROUGH` | task.created | Update cache with new data | Keep frequently accessed data fresh |
| `LAZY` | Future: mark as stale | Keep in cache, flag for refresh | Reduce cache misses |

### 3. Cache Refresh - TTL Management

```python
from src.dapr import get_refresh_strategy

refresh = get_refresh_strategy()

# Async function to fetch fresh data from DB
async def fetch_task_from_db(task_id: str):
    # Query database
    return await db.tasks.find_by_id(task_id)

# On-demand refresh with fallback
fresh_data = await refresh.refresh_on_demand(
    task_id="task-123",
    fetch_fn=fetch_task_from_db,
)

# Bulk refresh (only refreshes stale items)
task_ids = ["task-1", "task-2", "task-3"]
data_map = await refresh.refresh_bulk(
    task_ids=task_ids,
    fetch_fn=fetch_task_from_db,
)
```

## Recovery Strategies

### StateRecoveryManager - Resilience Patterns

#### Cache-First Strategy

```python
from src.dapr import get_recovery_manager, RecoveryStrategy

manager = get_recovery_manager()

async def fetch_task(task_id: str):
    return await db.tasks.find_by_id(task_id)

# Try cache first, fall back to database
result = await manager.get_task_with_recovery(
    task_id="task-123",
    fetch_from_db=fetch_task,
    strategy=RecoveryStrategy.CACHE_FIRST,
)

if result.success:
    print(f"Source: {result.source}")  # "cache" or "database"
    print(f"Data: {result.data}")
else:
    print(f"Error: {result.error}")

# Record recovery attempt for metrics
manager.record_recovery_attempt("task-123", result.success)
```

#### Database-First Strategy

```python
# Try database first, fall back to cache (useful for consistency)
result = await manager.get_task_with_recovery(
    task_id="task-123",
    fetch_from_db=fetch_task,
    strategy=RecoveryStrategy.DB_FIRST,
)
```

#### Dual-Check Strategy

```python
# Check both cache and database, ensure consistency
result = await manager.get_task_with_recovery(
    task_id="task-123",
    fetch_from_db=fetch_task,
    strategy=RecoveryStrategy.DUAL_CHECK,
)
# If cache and DB differ, cache is updated automatically
```

#### Bypass-Cache Strategy

```python
# Always fetch from database, skip cache (for sensitive ops)
result = await manager.get_task_with_recovery(
    task_id="task-123",
    fetch_from_db=fetch_task,
    strategy=RecoveryStrategy.BYPASS_CACHE,
)
```

### State Synchronization

#### Sync Cache from Database

```python
# Restore cache from database for a single task
success = await manager.sync_cache_with_db(
    task_id="task-123",
    fetch_from_db=fetch_task,
)
```

#### Bulk Cache Recovery

```python
# Recover all tasks for a user after cache loss
async def fetch_user_tasks(user_id: str):
    return await db.tasks.find_all_by_user(user_id)

success = await manager.recover_from_cache_loss(
    user_id="user456",
    fetch_user_tasks=fetch_user_tasks,
)
```

#### Consistency Checking

```python
# Check if cache matches database
check = await manager.check_consistency(
    task_id="task-123",
    fetch_from_db=fetch_task,
)

print(f"Consistent: {check['consistent']}")  # True/False
print(f"Cached: {check['cached']}")          # True/False
print(f"In DB: {check['in_database']}")      # True/False
```

## Integration with Event System

### Complete Event-to-Cache Flow

```python
from fastapi import FastAPI, Depends
from src.dapr import (
    get_pubsub_client,
    get_invalidation_strategy,
    get_task_cache_repository,
)

app = FastAPI()

# Task update handler
@app.post("/tasks/{task_id}")
async def update_task(
    task_id: str,
    updates: dict,
    cache=Depends(get_task_cache_repository),
    pubsub=Depends(get_pubsub_client),
):
    # Update database
    updated_task = await db.tasks.update(task_id, updates)

    # Invalidate cache (will happen via event)
    # (No need to manually invalidate)

    # Publish event (triggers cache invalidation in subscribers)
    await pubsub.publish_task_updated(
        task_id=task_id,
        updated_fields=updates,
    )

    return updated_task


# Event subscription handler
@app.post("/subscribe/task-updates")
async def on_task_updated(event_data: dict):
    from src.dapr import get_invalidation_strategy

    # Deserialize event
    event = Event.from_dict(event_data)

    # Handle cache invalidation
    strategy = get_invalidation_strategy()
    await strategy.handle_event(event)

    return {"status": "processed"}
```

### Cached Task Retrieval

```python
from src.dapr import get_recovery_manager, RecoveryStrategy

@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    manager = get_recovery_manager()

    async def fetch_from_db(tid: str):
        return await db.tasks.find_by_id(tid)

    # Get with cache, fall back to DB
    result = await manager.get_task_with_recovery(
        task_id=task_id,
        fetch_from_db=fetch_from_db,
        strategy=RecoveryStrategy.CACHE_FIRST,
    )

    if result.success:
        return {
            "data": result.data,
            "source": result.source,  # "cache" or "database"
            "timestamp": result.timestamp,
        }
    else:
        raise HTTPException(status_code=404, detail=result.error)
```

## State Key Patterns

All state keys follow consistent naming conventions:

```python
from src.dapr import StateKeys

# Task cache key
key = StateKeys.task_cache_key("task-123")
# → "task:task-123"

# User's task list key
key = StateKeys.user_tasks_key("user456")
# → "user_tasks:user456"

# Reminder queue key
key = StateKeys.reminder_queue_key()
# → "reminder_queue"

# Service status key
key = StateKeys.service_status_key("notification-service")
# → "service_status:notification-service"
```

## Configuration

### Default Settings

```python
# In .env or config
DAPR_HOST=localhost          # Dapr sidecar host
DAPR_PORT=3500               # Dapr sidecar HTTP port
STATE_STORE_NAME=phase-v-state  # Dapr state store name

# Cache TTL (seconds)
CACHE_DEFAULT_TTL=3600       # 1 hour for tasks
CACHE_LONG_TTL=86400         # 24 hours for user lists

# Refresh interval
REFRESH_INTERVAL_SECONDS=300  # 5 minutes
```

### Programmatic Configuration

```python
# Custom cache repository
from src.dapr import TaskCacheRepository, get_state_client

state_client = get_state_client()
custom_cache = TaskCacheRepository(state_client)

# Cache with 30-minute TTL
await custom_cache.cache_task(
    "task-123",
    task_data,
    ttl_seconds=1800,  # 30 minutes
)
```

## Monitoring and Metrics

### Cache Metrics

```python
cache = get_task_cache_repository()

# Get cache performance metrics
metrics = cache.get_metrics()
# {
#   "cache_hits": 150,
#   "cache_misses": 25,
#   "total_requests": 175,
#   "hit_rate_percent": 85.71
# }

print(f"Cache hit rate: {metrics['hit_rate_percent']}%")
```

### Recovery Statistics

```python
manager = get_recovery_manager()

# Get stats for specific task
stats = manager.get_recovery_stats("task-123")
# {
#   "task_id": "task-123",
#   "total_attempts": 10,
#   "success_count": 9,
#   "failure_count": 1,
#   "success_rate": 90.0
# }

# Get stats for all tasks
all_stats = manager.get_recovery_stats()
```

### Observability Integration

```python
import logging

# Enable debug logging
logging.getLogger("src.dapr.cache").setLevel(logging.DEBUG)
logging.getLogger("src.dapr.recovery").setLevel(logging.DEBUG)

# Log messages:
# "Cached task: task-123 (TTL: 3600s)"
# "Cache hit for task: task-123"
# "Cache miss for task: task-123"
# "Invalidated cache for task: task-123"
# "Syncing cache for task-123 from database"
```

## Best Practices

### When to Cache

✅ **Cache these:**
- Frequently accessed tasks (>5 times per hour)
- User's task lists
- Task metadata (priority, status)
- Recently completed tasks

❌ **Don't cache:**
- Sensitive user data (without encryption)
- Rapidly changing data
- Large task lists (>10,000 items)
- Real-time audit data

### Cache Invalidation Strategy

| Scenario | Strategy | Rationale |
|----------|----------|-----------|
| Task property updated | IMMEDIATE | Users expect instant reflection |
| Task completed | IMMEDIATE | Status changes immediately |
| Task deleted | IMMEDIATE | Remove from cache completely |
| Task created | WRITE_THROUGH | Keep new data fresh |
| Batch updates | DUAL_CHECK | Ensure consistency |

### Error Handling

```python
from src.dapr import get_recovery_manager, RecoveryStrategy

async def get_task_safely(task_id: str):
    manager = get_recovery_manager()

    async def fetch_from_db(tid: str):
        try:
            return await db.tasks.find_by_id(tid)
        except Exception as e:
            logger.error(f"Database error: {e}")
            return None

    # Try cache first, then DB, handle gracefully
    result = await manager.get_task_with_recovery(
        task_id=task_id,
        fetch_from_db=fetch_from_db,
        strategy=RecoveryStrategy.CACHE_FIRST,
    )

    if result.success:
        return result.data
    else:
        # Cache and DB both unavailable
        logger.error(f"Failed to retrieve task {task_id}: {result.error}")
        # Return cached data if available, or fail gracefully
        raise HTTPException(status_code=503, detail="Service unavailable")
```

## Troubleshooting

### Issue: Cache hits are too low

**Symptoms**: Hit rate < 50%

**Causes**:
- Tasks accessed once and discarded
- TTL too short (1 hour → 30 min)
- Cache invalidated too frequently

**Solutions**:
1. Increase TTL: `await cache.cache_task(task_id, data, ttl_seconds=7200)`
2. Review invalidation rules
3. Profile access patterns

### Issue: Cache misses after updates

**Symptoms**: Updated task appears stale in cache

**Causes**:
- Event not reaching cache invalidation handler
- Dapr sidecar not running
- PostgreSQL state store connection issues

**Solutions**:
1. Verify Dapr sidecar is running: `docker ps | grep daprd`
2. Check PostgreSQL connection: `SELECT COUNT(*) FROM dapr_state;`
3. Enable debug logging
4. Review Kafka event flow

### Issue: Cache-database inconsistency

**Symptoms**: `check_consistency` returns `consistent: false`

**Causes**:
- Concurrent updates bypassing cache
- Database transaction isolation issues
- Cache expiration during update

**Solutions**:
1. Use DUAL_CHECK recovery strategy
2. Implement cache versioning
3. Implement optimistic locking in database

## Performance Tuning

### Cache Hit Rate Optimization

```python
# Monitor and adjust
cache = get_task_cache_repository()

async def monitor_cache():
    while True:
        metrics = cache.get_metrics()
        hit_rate = metrics['hit_rate_percent']

        if hit_rate < 70:
            logger.warning(f"Low cache hit rate: {hit_rate}%")
            # Increase TTL or adjust invalidation strategy

        await asyncio.sleep(60)  # Check every minute
```

### Bulk Operation Optimization

```python
# Instead of multiple cache hits
# ❌ Inefficient
for task_id in task_ids:
    task = await cache.get_cached_task(task_id)

# ✅ Efficient (single Dapr call)
tasks = await cache.get_bulk_cached_tasks(task_ids)
```

## References

- [Dapr State Management](https://docs.dapr.io/building-blocks/state-management/)
- [Dapr State Store API](https://docs.dapr.io/reference/api/state_api/)
- [Cache Invalidation Patterns](https://www.cloudflare.com/learning/cdn/what-is-cache-invalidation/)
- [Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)
- [Database Connection Pooling](https://en.wikipedia.org/wiki/Connection_pool)
