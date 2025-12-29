# Docker Compose Environment

Local development environment for Phase V Advanced Cloud Deployment.

## Services

### PostgreSQL
- **Image**: postgres:16-alpine
- **Port**: 5432
- **Database**: neondb
- **User**: neondb_owner
- **Password**: password
- **Volume**: postgres_data
- **Health Check**: pg_isready every 10s

Creates three schemas during init:
- `tasks_schema` - Task Service
- `notifications_schema` - Notification Service
- `audit_schema` - Audit Service

### Kafka (Redpanda)
- **Image**: redpanda:latest
- **Kafka Port**: 9092 (internal), 19092 (external)
- **PandaProxy Port**: 8082 (internal), 18082 (external)
- **Volume**: redpanda_data
- **Health Check**: rpk cluster info every 10s

Topics created on startup:
- `task-events` - Task CRUD operations (compact, 30 days retention)
- `reminders` - Reminder state changes (compact)
- `task-updates` - Real-time client sync (delete, 7 days retention)
- `audit-events` - Audit trail (compact, infinite retention)

### Dapr Placement Service
- **Image**: daprio/dapr:1.13.0
- **Port**: 50005
- **Purpose**: Service discovery for Dapr sidecars (required for local development)

## Quick Start

### Using the Startup Script (Recommended)

```bash
# Make scripts executable (first time only)
chmod +x docker/*.sh

# Start all services
./docker/startup.sh

# Check health
./docker/health-check.sh

# Stop services
./docker/cleanup.sh
```

### Using Make Commands

```bash
make setup    # Install dependencies
make up       # Start services
make health   # Check health
make down     # Stop services
make clean    # Remove containers and volumes
```

### Using Docker Compose Directly

```bash
# Copy .env from example
cp .env.example .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f postgres
docker-compose logs -f redpanda

# Stop services
docker-compose down

# Remove volumes (clean slate)
docker-compose down -v
```

## Service Verification

### PostgreSQL
```bash
# Connect to database
docker-compose exec postgres psql -U neondb_owner -d neondb

# List schemas
\dn

# List tables in tasks_schema
\dt tasks_schema.*

# Exit
\q
```

### Kafka
```bash
# List topics
docker-compose exec redpanda rpk topic list

# Describe topic
docker-compose exec redpanda rpk topic describe task-events

# Produce test message
docker-compose exec redpanda rpk topic produce task-events

# Consume messages
docker-compose exec redpanda rpk topic consume task-events
```

### Dapr
```bash
# Check Dapr placement service
docker-compose ps placement

# Logs
docker-compose logs placement
```

## Common Tasks

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
docker-compose logs -f redpanda
docker-compose logs -f placement
```

### Restart a Service
```bash
docker-compose restart postgres
docker-compose restart redpanda
```

### Access PostgreSQL CLI
```bash
docker-compose exec postgres psql -U neondb_owner -d neondb
```

### Execute Command in Container
```bash
docker-compose exec [service] [command]

# Examples:
docker-compose exec postgres pg_dump -U neondb_owner neondb > backup.sql
docker-compose exec redpanda rpk topic list
```

### Check Container Status
```bash
docker-compose ps

# Detailed info
docker-compose ps -a
```

## Troubleshooting

### Services Won't Start
```bash
# Check Docker daemon
docker ps

# View error logs
docker-compose logs

# Rebuild containers
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

### PostgreSQL Connection Issues
```bash
# Check if service is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres pg_isready -U neondb_owner

# View logs
docker-compose logs postgres
```

### Kafka Connection Issues
```bash
# Check if service is running
docker-compose ps redpanda

# Check cluster status
docker-compose exec redpanda rpk cluster info

# View logs
docker-compose logs redpanda
```

### Port Already in Use
```bash
# Find process using port
lsof -i :5432        # PostgreSQL
lsof -i :19092       # Kafka
lsof -i :50005       # Dapr

# Or in docker-compose.yml, change external port:
# ports:
#   - "15432:5432"   # Changed from 5432
```

## Environment Variables

See `.env.example` for all available variables. Key ones:
- `DATABASE_URL` - PostgreSQL connection string
- `KAFKA_BROKERS` - Kafka broker addresses
- `DAPR_HOST`, `DAPR_PORT` - Dapr sidecar endpoints

## Network

Docker Compose creates a bridge network `phase-v-network`:
- Services communicate via service name (e.g., `postgres:5432`)
- External access via localhost and mapped ports

## Data Persistence

Volumes:
- `postgres_data` - PostgreSQL database files
- `redpanda_data` - Kafka log files

To reset all data:
```bash
docker-compose down -v
docker-compose up -d
```

## Phase 2 Preparation

Once services are running, Phase 2 (Foundation) will:
1. Create database tables via Alembic migrations
2. Initialize Dapr components (Pub/Sub, State, Secrets)
3. Deploy service sidecars (task-service, notification-service, audit-service)
4. Set up event schemas and subscriptions

## See Also

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [PostgreSQL Docker Image](https://hub.docker.com/_/postgres)
- [Redpanda Docker Hub](https://hub.docker.com/r/redpanda/redpanda)
- [Dapr Documentation](https://docs.dapr.io/)
