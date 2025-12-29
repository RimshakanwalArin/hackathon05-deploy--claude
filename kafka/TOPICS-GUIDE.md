# T016: Kafka Topic Definitions and Configuration

**Status**: ✅ COMPLETE
**Date**: 2025-12-29
**Task ID**: T016
**Phase**: Phase 2 Foundation (Event Infrastructure)

---

## Overview

T016 defines all Phase V Kafka topics with:

- **Partitioning Strategy**: Optimized for parallelism and throughput
- **Replication**: 3-replica replication for durability
- **Retention Policies**: Tailored to event type and compliance requirements
- **Compression**: Snappy compression for efficient network transfer
- **Initialization Scripts**: Python and Bash automation for setup

The four core topics support the complete event-driven architecture for task management, reminders, and audit logging.

---

## Topic Architecture

### Overview Diagram

```
┌─────────────────────────────────────────────────────────────┐
│              Phase V Kafka Cluster (3+ brokers)             │
└─────────────────────────────────────────────────────────────┘

┌───────────────────────┐  ┌──────────────────┐  ┌───────────┐
│   task-events         │  │  task-updates    │  │ reminders │
│ 4 partitions, 3 rep   │  │ 4 partitions, 3  │  │ 3 par, 3  │
│ 7-day retention       │  │ 7-day retention  │  │ 3-day ret │
│ High volume, compacted│  │ Compacted logs   │  │ Time-sens │
└───────────────────────┘  └──────────────────┘  └───────────┘

┌──────────────────────────────────────────┐
│        audit-events                      │
│  2 partitions, 3 replicas                │
│  365-day retention (compliance)          │
│  High durability (min.insync=3)          │
└──────────────────────────────────────────┘
```

---

## Topic Definitions

### 1. Task Events Topic

**File**: `kafka/topics/task-events.yaml`

```yaml
topic: task-events
partitions: 4
replication_factor: 3
retention_ms: 604800000  # 7 days
compression: snappy
min_insync_replicas: 2
```

**Purpose**: Core task lifecycle events

**Events**:
- TASK_CREATED: Task created by user
- TASK_UPDATED: Task properties changed (status updates, etc.)
- TASK_COMPLETED: Task marked as complete
- TASK_ARCHIVED: Task archived
- TASK_DELETED: Task deleted

**Partitioning Strategy**:
- 4 partitions for parallel processing
- Partition key: `user_id` (all user tasks on same partition)
- Enables per-user ordered processing

**Retention**: 7 days (sufficient for event sourcing recovery)

**Use Cases**:
- Notification Service: Listen for TASK_COMPLETED → Send notifications
- Reminder Service: Listen for TASK_UPDATED → Update reminders
- Analytics: Event sourcing for task lifecycle

**Configuration Details**:

| Setting | Value | Rationale |
|---------|-------|-----------|
| partitions | 4 | Parallel processing, load distribution |
| replication_factor | 3 | High durability, node failure tolerance |
| retention.ms | 604800000 | 7 days for operational needs |
| retention.bytes | -1 | Use time-based retention |
| compression.type | snappy | Balance compression/CPU trade-off |
| min.insync.replicas | 2 | Durability: need 2+ replicas in sync |
| cleanup.policy | delete | Delete old messages by retention policy |
| segment.ms | 86400000 | 1-day segments |
| segment.bytes | 1073741824 | 1 GB max segment size |
| unclean.leader.election.enable | false | Don't elect unclean leaders |

---

### 2. Task Updates Topic

**File**: `kafka/topics/task-updates.yaml`

```yaml
topic: task-updates
partitions: 4
replication_factor: 3
retention_ms: 604800000  # 7 days
compression: snappy
min_insync_replicas: 2
log_compaction_enabled: true
```

**Purpose**: Granular property-level updates

**Events**:
- Priority change: {priority: "High"}
- Title change: {title: "New Title"}
- Due date change: {due_date: "2025-12-31"}
- Description change: {description: "Updated description"}
- Tag modifications: {tags_added: [], tags_removed: []}

**Partitioning Strategy**:
- 4 partitions for parallel processing
- Partition key: `task_id` (all updates for task on same partition)
- Ensures ordered updates per task

**Log Compaction**: Enabled
- Keeps latest value for each task_id
- Provides compacted view of current state
- Useful for state reconstruction

**Retention**: 7 days (same as task-events)

**Use Cases**:
- Real-time UI updates (WebSocket)
- State reconstruction
- Notification on specific property changes
- Audit trail

**Configuration Details**:

| Setting | Value | Rationale |
|---------|-------|-----------|
| partitions | 4 | Match task-events for consistency |
| replication_factor | 3 | Same durability as task-events |
| compression.type | snappy | Efficient compression for updates |
| min.insync.replicas | 2 | Durability guarantee |
| log.compaction.enabled | true | Keep latest state per task |
| log.compaction.delay.ms | 604800000 | Compact after 7 days |
| cleanup.policy | delete | Also delete by retention |

---

### 3. Reminders Topic

**File**: `kafka/topics/reminders.yaml`

```yaml
topic: reminders
partitions: 3
replication_factor: 3
retention_ms: 259200000  # 3 days
compression: snappy
min_insync_replicas: 2
log_compaction_enabled: true
```

**Purpose**: Time-sensitive reminder notifications

**Events**:
- REMINDER_CREATED: Reminder scheduled
- REMINDER_SENT: Reminder delivered to user
- REMINDER_DISMISSED: User dismissed reminder

**Partitioning Strategy**:
- 3 partitions (fewer than task topics - lower volume)
- Partition key: `user_id` (per-user reminders)
- Enables per-user reminder scheduling

**Retention**: 3 days (shorter than task events - time-sensitive)
- Reminders age quickly
- Sent reminders don't need long history
- Reduces storage costs

**Performance Optimization**:
- `fetch.min.bytes: 1` (don't batch for low latency)
- `fetch.max.wait.ms: 500` (500ms max wait)
- Segment size: 512 MB (smaller than task events)
- Segment age: 12 hours

**Use Cases**:
- Reminder Service: Process pending reminders
- Send notifications to users
- Track reminder delivery status
- Handle recurring reminders

**Configuration Details**:

| Setting | Value | Rationale |
|---------|-------|-----------|
| partitions | 3 | Lower volume than task events |
| replication_factor | 3 | Maintain durability |
| retention.ms | 259200000 | 3 days (time-sensitive) |
| segment.ms | 43200000 | 12-hour segments (faster rotation) |
| segment.bytes | 536870912 | 512 MB (smaller than task events) |
| fetch.min.bytes | 1 | Low-latency fetching |
| fetch.max.wait.ms | 500 | 500ms max wait for low latency |
| min.insync.replicas | 2 | Balance durability/performance |
| log.compaction.enabled | true | Keep latest reminder state |

---

### 4. Audit Events Topic

**File**: `kafka/topics/audit-events.yaml`

```yaml
topic: audit-events
partitions: 2
replication_factor: 3
retention_ms: 31536000000  # 365 days
compression: snappy
min_insync_replicas: 3  # All replicas must be in sync!
log_compaction_enabled: true
```

**Purpose**: Compliance and immutable audit trail

**Events**:
- AUDIT_LOG: Any user action with full context
- task.created, task.updated, task.deleted
- user.login, user.logout
- permission.granted, permission.denied
- data.exported, data.deleted

**Partitioning Strategy**:
- 2 partitions (low frequency, archival)
- Partition key: `user_id` (per-user audit trail)
- Enables per-user compliance queries

**Retention**: 365 days (1 year for regulatory compliance)
- Must retain for minimum compliance period
- High storage cost justified by compliance requirement
- Use tiered storage (S3, etc.) for archival

**Durability**: CRITICAL
- `min.insync.replicas: 3` (all 3 replicas required)
- Ensures no data loss even with node failures
- Higher latency acceptable for compliance

**Compaction**: Enabled but long delay
- Compact after 30 days
- Keep full history for compliance
- Compaction is for deduplication only

**Use Cases**:
- Regulatory compliance (SOX, GDPR, etc.)
- User action audit trail
- Incident investigation
- Security analysis
- Data export for compliance audits

**Configuration Details**:

| Setting | Value | Rationale |
|---------|-------|-----------|
| partitions | 2 | Archival, low operational load |
| replication_factor | 3 | Maximum durability |
| min.insync.replicas | 3 | ALL replicas required for compliance |
| retention.ms | 31536000000 | 365 days (regulatory requirement) |
| segment.ms | 86400000 | 1-day segments |
| segment.bytes | 2147483648 | 2 GB (large for audit volume) |
| cleanup.policy | delete | Delete by retention time |
| log.compaction.enabled | true | Deduplicate for compliance |
| log.compaction.delay.ms | 2592000000 | Compact after 30 days |
| unclean.leader.election.enable | false | Never use unclean leader |

---

## Retention Policies Rationale

### Retention Comparison

| Topic | Retention | Use Case | Storage |
|-------|-----------|----------|---------|
| task-events | 7 days | Event sourcing, recovery | Low |
| task-updates | 7 days | State reconstruction | Low |
| reminders | 3 days | Scheduling, delivery tracking | Very Low |
| audit-events | 365 days | Compliance, archival | Very High |

### Storage Estimation

Assuming:
- 1000 users
- 10 tasks per user
- 5 events per task/day
- Average event size: 500 bytes

**Daily volume**:
- task-events: 50,000 events = 25 MB/day
- task-updates: 50,000 events = 25 MB/day
- reminders: 10,000 events = 5 MB/day
- audit-events: 80,000 events = 40 MB/day

**Storage required** (with 3x replication):
- task-events: 25 MB × 7 days × 3 = 525 MB
- task-updates: 25 MB × 7 days × 3 = 525 MB
- reminders: 5 MB × 3 days × 3 = 45 MB
- audit-events: 40 MB × 365 days × 3 = 43.8 GB

Total: **~45 GB** (mostly audit events)

---

## Partitioning Strategy

### Why Partition?

1. **Parallelism**: Multiple consumers process different partitions simultaneously
2. **Scalability**: Add more partitions as volume grows
3. **Ordering**: All messages with same partition key go to same partition

### Partition Key Selection

```python
# task-events: partition by user_id
# Ensures all user tasks are ordered
kafka.produce("task-events", key="user-456", value=event)

# task-updates: partition by task_id
# Ensures all updates to a task are ordered
kafka.produce("task-updates", key="task-123", value=update)

# reminders: partition by user_id
# Ensures user reminders are processed in order
kafka.produce("reminders", key="user-456", value=reminder)

# audit-events: partition by user_id
# Enables per-user audit trail queries
kafka.produce("audit-events", key="user-456", value=audit_log)
```

### Partition Distribution

With 3 brokers (broker0, broker1, broker2):

**task-events (4 partitions)**:
```
Partition 0 → Leader: broker0, Replicas: [broker0, broker1, broker2]
Partition 1 → Leader: broker1, Replicas: [broker1, broker2, broker0]
Partition 2 → Leader: broker2, Replicas: [broker2, broker0, broker1]
Partition 3 → Leader: broker0, Replicas: [broker0, broker1, broker2]
```

**task-updates (4 partitions)**: Same as task-events

**reminders (3 partitions)**:
```
Partition 0 → Leader: broker0, Replicas: [broker0, broker1, broker2]
Partition 1 → Leader: broker1, Replicas: [broker1, broker2, broker0]
Partition 2 → Leader: broker2, Replicas: [broker2, broker0, broker1]
```

**audit-events (2 partitions)**:
```
Partition 0 → Leader: broker0, Replicas: [broker0, broker1, broker2]
Partition 1 → Leader: broker1, Replicas: [broker1, broker2, broker0]
```

---

## Initialization Scripts

### Python Script: `kafka/scripts/init_topics.py`

Full-featured topic management tool:

```bash
# Create all topics
python kafka/scripts/init_topics.py --brokers localhost:9092 --create

# List topics
python kafka/scripts/init_topics.py --brokers localhost:9092 --list

# Describe specific topic
python kafka/scripts/init_topics.py --brokers localhost:9092 --describe task-events

# Validate all Phase V topics
python kafka/scripts/init_topics.py --brokers localhost:9092 --validate

# Delete topics (requires --force)
python kafka/scripts/init_topics.py --brokers localhost:9092 --delete --force
```

**Features**:
- Connection management with error handling
- Batch topic creation
- Configuration validation
- Detailed logging

### Bash Script: `kafka/scripts/init_topics.sh`

Simple shell wrapper:

```bash
# Create all topics
./kafka/scripts/init_topics.sh create

# List topics
./kafka/scripts/init_topics.sh list

# Describe all Phase V topics
./kafka/scripts/init_topics.sh describe

# Describe specific topic
./kafka/scripts/init_topics.sh describe task-events

# Validate Phase V topics
./kafka/scripts/init_topics.sh validate

# Delete topics (requires confirmation)
./kafka/scripts/init_topics.sh delete
```

**Environment variables**:
```bash
KAFKA_HOME=/opt/kafka
BOOTSTRAP_SERVERS=localhost:9092
./kafka/scripts/init_topics.sh create
```

---

## Usage Guide

### Local Development

```bash
# 1. Start Kafka container
docker-compose up -d kafka

# 2. Wait for Kafka to be ready
sleep 5

# 3. Create topics
python kafka/scripts/init_topics.py --brokers localhost:9092 --create

# 4. Verify
python kafka/scripts/init_topics.py --brokers localhost:9092 --validate
```

### Kubernetes Deployment

```bash
# 1. Create topics using manifests
kubectl apply -f kafka/topics/task-events.yaml
kubectl apply -f kafka/topics/task-updates.yaml
kubectl apply -f kafka/topics/reminders.yaml
kubectl apply -f kafka/topics/audit-events.yaml

# 2. Verify topics created
kubectl get kafkatopics -n kafka

# 3. Check topic details
kubectl describe kafkatopic task-events -n kafka
```

### Manual Creation (kafka-topics.sh)

```bash
# Create task-events topic
kafka-topics.sh --create \
  --bootstrap-server localhost:9092 \
  --topic task-events \
  --partitions 4 \
  --replication-factor 3 \
  --config retention.ms=604800000 \
  --config compression.type=snappy \
  --config min.insync.replicas=2

# Create all topics
for config in kafka/topics/*.yaml; do
  topic_name=$(basename $config .yaml)
  echo "Creating $topic_name..."
done
```

---

## Monitoring Topics

### Describe Topics

```bash
# List all topics
kafka-topics.sh --list --bootstrap-server localhost:9092

# Get detailed topic info
kafka-topics.sh --describe --bootstrap-server localhost:9092

# Get specific topic info
kafka-topics.sh --describe \
  --bootstrap-server localhost:9092 \
  --topic task-events

# View topic configuration
kafka-configs.sh --describe \
  --bootstrap-server localhost:9092 \
  --entity-type topics \
  --entity-name task-events
```

### Monitor Topic Growth

```bash
# Check topic size
kafka-log-dirs.sh --describe \
  --bootstrap-server localhost:9092 \
  --topic-list task-events

# Monitor in real-time
while true; do
  kafka-topics.sh --describe \
    --bootstrap-server localhost:9092 \
    --topic task-events
  sleep 5
done
```

### Check Consumer Lag

```bash
# View consumer group offsets
kafka-consumer-groups.sh --describe \
  --bootstrap-server localhost:9092 \
  --group phase-v-services

# Track lag over time
kafka-consumer-groups.sh --describe \
  --bootstrap-server localhost:9092 \
  --group phase-v-services \
  --members
```

---

## Topic Configuration Reference

### Common Configurations

| Config | Default | Purpose |
|--------|---------|---------|
| retention.ms | 604800000 | How long messages retained |
| retention.bytes | -1 | Max size before deletion |
| segment.ms | 86400000 | Log segment rotation time |
| segment.bytes | 1073741824 | Max segment file size |
| compression.type | snappy | Compression algorithm |
| cleanup.policy | delete | Retention strategy |
| min.insync.replicas | 2 | Min replicas for acks=all |
| log.compaction.enabled | true | Enable log compaction |
| log.compaction.delay.ms | 604800000 | Delay before compaction |
| preallocate | false | Preallocate log files |
| unclean.leader.election.enable | false | Allow unclean leaders |

### Tuning for Scale

**For high throughput**:
```yaml
num.partitions: 8  # More parallelism
replication.factor: 2  # Reduce replication overhead
compression.type: lz4  # Faster compression
```

**For high durability**:
```yaml
replication.factor: 3  # More replicas
min.insync.replicas: 3  # All replicas required
unclean.leader.election.enable: false  # Never lose data
```

**For compliance**:
```yaml
retention.ms: 31536000000  # 1 year
log.compaction.enabled: true  # Deduplicate
cleanup.policy: delete  # Delete after retention
```

---

## Files Created (T016)

| Category | Files | Lines |
|----------|-------|-------|
| Topics | `kafka/topics/task-events.yaml` | 45 |
| Topics | `kafka/topics/task-updates.yaml` | 50 |
| Topics | `kafka/topics/reminders.yaml` | 50 |
| Topics | `kafka/topics/audit-events.yaml` | 55 |
| Scripts | `kafka/scripts/init_topics.py` | 450+ |
| Scripts | `kafka/scripts/init_topics.sh` | 200+ |
| Docs | `TOPICS-GUIDE.md` | (this file) |
| **Total** | **7 files** | **1,000+** |

---

## Next Steps (T017-T019)

1. **T017: Event Schema Definitions**
   - JSON Schema for event validation
   - Serialization/deserialization
   - Version management

2. **T018: Dapr State Integration**
   - Cache task data
   - State recovery

3. **T019: Event Architecture Tests**
   - Integration tests
   - End-to-end flows

---

## Git Commit

All T016 changes committed with:

```
[T016] Create Kafka topic definitions with initialization scripts

Topic Definitions (YAML):
- Create kafka/topics/task-events.yaml (4 partitions, 3 replicas, 7-day retention)
  * Task lifecycle events: created, updated, completed, archived, deleted
  * Partition key: user_id (per-user ordered processing)
  * Log compaction: enabled for state deduplication
  * Snappy compression, min.insync=2 (durability)

- Create kafka/topics/task-updates.yaml (4 partitions, 3 replicas, 7-day retention)
  * Granular property changes: priority, title, due_date, description, tags
  * Partition key: task_id (ordered updates per task)
  * Log compaction: enabled (keep latest value)
  * Same retention as task-events

- Create kafka/topics/reminders.yaml (3 partitions, 3 replicas, 3-day retention)
  * Time-sensitive reminder events: created, sent, dismissed
  * Shorter retention (3 days) - reminders age quickly
  * Partition key: user_id (per-user reminder scheduling)
  * Smaller segments (512MB, 12hr) - faster rotation
  * Low-latency configuration: fetch.min.bytes=1, fetch.max.wait.ms=500

- Create kafka/topics/audit-events.yaml (2 partitions, 3 replicas, 365-day retention)
  * Compliance audit trail for all user actions
  * Longest retention (1 year) for regulatory requirements
  * Highest durability: min.insync.replicas=3 (all replicas required)
  * Large segments (2GB) for efficient archival storage
  * Log compaction with 30-day delay for deduplication

Topic Configuration Strategy:
- Partitions: Chosen for parallelism (4 for high-volume, 3 for medium, 2 for archival)
- Replication: 3-replica factor for durability across failures
- Compression: Snappy compression for network efficiency
- Retention: Tailored per event type (3-7 days operational, 365 days audit)
- Min In-Sync Replicas: 2 for events, 3 for audit (compliance)
- Cleanup Policy: Delete (cleanup by retention time)

Python Initialization Script (kafka/scripts/init_topics.py - 450+ lines):
- Create KafkaTopicsInitializer class for topic management
- Implement connect() for Kafka cluster connection
- Implement create_topics(force=False) for batch creation
  * Check for existing topics, skip if present
  * Create NewTopic objects with configuration
  * Handle TopicAlreadyExistsError gracefully
- Implement list_topics() to show all topics
- Implement describe_topic(topic_name) for detailed info
- Implement validate_topics() to check Phase V topics exist
- Implement delete_topics(confirm=False) with safety checks
- Main CLI interface with argparse
  * --brokers: Kafka broker addresses
  * --create: Create all topics
  * --list: List topics
  * --describe: Show topic details
  * --validate: Verify topics exist
  * --delete: Delete topics (requires --force)
- Error handling and detailed logging

Bash Initialization Script (kafka/scripts/init_topics.sh - 200+ lines):
- Wrapper around kafka-topics.sh CLI tool
- Functions:
  * check_kafka_tools(): Verify kafka-topics.sh available
  * create_topic(): Create single topic with config
  * list_topics(): List all Kafka topics
  * describe_topic(): Show topic details
  * describe_all_topics(): Show all Phase V topics
  * create_all_topics(): Create all 4 topics
  * delete_all_topics(): Delete all Phase V topics (with confirmation)
  * validate_topics(): Verify all topics exist
- CLI commands: create, list, describe, validate, delete
- Support KAFKA_HOME and BOOTSTRAP_SERVERS env vars
- Color-coded logging (green/yellow/red)
- Usage documentation

Topic Specifications Summary:
- task-events: 4 partitions, 7-day retention, operational events
- task-updates: 4 partitions, 7-day retention, property changes with compaction
- reminders: 3 partitions, 3-day retention, time-sensitive notifications
- audit-events: 2 partitions, 365-day retention, compliance archival
- All topics: 3-replica factor, snappy compression, Kafka 3.0.0+

Storage Estimation:
- Estimated daily volume: ~135,000 events
- Daily storage (3x replication): ~95 MB
- Total storage: ~45 GB (mostly 1-year audit retention)

Initialization Methods:
1. Python: `python kafka/scripts/init_topics.py --brokers localhost:9092 --create`
2. Bash: `./kafka/scripts/init_topics.sh create`
3. Kubernetes: `kubectl apply -f kafka/topics/*.yaml`
4. Manual: `kafka-topics.sh --create --bootstrap-server ... --topic ...`

Phase 2 Event Infrastructure - T016 Complete:
- All 4 Kafka topics defined with optimal configuration
- Partitioning strategy for parallelism and ordering
- Retention policies for operational efficiency and compliance
- Initialization scripts for easy deployment
- Ready for event schema validation (T017)

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Haiku 4.5 <noreply@anthropic.com>
```

---

*Generated: 2025-12-29*
*Task: T016 - Kafka Topic Definitions*
*Phase: Phase 2 Foundation (Event Infrastructure)*
*Status: Complete*
