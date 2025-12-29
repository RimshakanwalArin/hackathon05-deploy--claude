# [T006 + T019] Task Service - Test Configuration
# Pytest fixtures and configuration for database, API, and event-driven architecture

import pytest
import json
from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient

# Import after setting up path
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main import app
from src.config import Settings
from src.dapr.pubsub import Event, EventType, Topic
from src.dapr.statestore import DaprStateStoreClient
from src.dapr.cache import TaskCacheRepository, CachedItem
from src.dapr.invalidation import CacheInvalidationStrategy, CacheRefreshStrategy
from src.dapr.recovery import StateRecoveryManager


# ==== Basic Fixtures (T006) ====

@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def sample_task_data():
    """Sample task data for testing"""
    return {
        "title": "Test Task",
        "description": "A test task for unit testing",
        "priority": "High",
        "due_date": "2025-12-31T23:59:59Z",
    }


@pytest.fixture
def sample_reminder_data():
    """Sample reminder data for testing"""
    return {
        "task_id": "550e8400-e29b-41d4-a716-446655440000",
        "remind_at": "2025-12-31T09:00:00Z",
        "due_at": "2025-12-31T23:59:59Z",
    }


# ==== Event-Driven Architecture Fixtures (T019) ====

@pytest.fixture
def settings():
    """Test settings configuration."""
    return Settings(
        DAPR_HOST="localhost",
        DAPR_PORT=3500,
        DATABASE_URL="sqlite:///test.db",
    )


@pytest.fixture
def extended_task_data():
    """Extended task data for event testing."""
    return {
        "id": "task-123",
        "title": "Complete milestone",
        "description": "Finish Phase 2 tasks",
        "priority": "high",
        "status": "open",
        "due_date": "2025-12-31T23:59:59Z",
    }


@pytest.fixture
def sample_event():
    """Sample event for testing."""
    return Event(
        event_type=EventType.TASK_CREATED,
        aggregate_id="task-123",
        user_id="user456",
        data={
            "task_id": "task-123",
            "title": "Complete milestone",
            "priority": "high",
        }
    )


@pytest.fixture
def sample_event_dict():
    """Sample event as dictionary."""
    return {
        "event_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "task.created",
        "version": "1.0",
        "timestamp": "2025-12-29T10:00:00Z",
        "source_service": "task-service",
        "aggregate_id": "task-123",
        "aggregate_type": "task",
        "user_id": "user456",
        "correlation_id": "corr-id-12345",
        "causation_id": None,
        "data": {
            "task_id": "task-123",
            "title": "Complete milestone",
            "priority": "high"
        },
        "metadata": {
            "ip_address": "192.168.1.100",
            "user_agent": "pytest/test",
            "request_id": "req-id-456"
        }
    }


@pytest.fixture
async def mock_state_client():
    """Mock DaprStateStoreClient for testing."""
    client = AsyncMock(spec=DaprStateStoreClient)
    client.save_state = AsyncMock(return_value=True)
    client.get_state = AsyncMock(return_value=None)
    client.delete_state = AsyncMock(return_value=True)
    client.bulk_save_state = AsyncMock(return_value=True)
    client.get_bulk_state = AsyncMock(return_value={})
    client.transaction = AsyncMock(return_value=True)
    return client


@pytest.fixture
def cache_repository(mock_state_client):
    """TaskCacheRepository instance for testing."""
    return TaskCacheRepository(mock_state_client)


@pytest.fixture
def invalidation_strategy(cache_repository):
    """CacheInvalidationStrategy instance for testing."""
    return CacheInvalidationStrategy(cache_repository)


@pytest.fixture
def refresh_strategy(cache_repository):
    """CacheRefreshStrategy instance for testing."""
    return CacheRefreshStrategy(cache_repository, refresh_interval_seconds=300)


@pytest.fixture
async def recovery_manager(cache_repository, mock_state_client):
    """StateRecoveryManager instance for testing."""
    return StateRecoveryManager(cache_repository, mock_state_client)


@pytest.fixture
def sample_cached_item():
    """Sample cached item with metadata."""
    return CachedItem(
        value={"id": "task-123", "title": "Test task"},
        cached_at="2025-12-29T10:00:00Z",
        ttl_seconds=3600,
        expires_at="2025-12-29T11:00:00Z",
    )


@pytest.fixture
def sample_tasks():
    """Sample list of tasks for bulk operations."""
    return [
        {"id": f"task-{i}", "title": f"Task {i}", "priority": "high"}
        for i in range(1, 4)
    ]


@pytest.fixture
def sample_events():
    """Sample list of events for batch operations."""
    return [
        Event(
            event_type=EventType.TASK_CREATED,
            aggregate_id="task-1",
            user_id="user456",
            data={"task_id": "task-1", "title": "Task 1"}
        ),
        Event(
            event_type=EventType.TASK_UPDATED,
            aggregate_id="task-2",
            user_id="user456",
            data={"task_id": "task-2", "updated_fields": {"status": "completed"}}
        ),
        Event(
            event_type=EventType.TASK_COMPLETED,
            aggregate_id="task-3",
            user_id="user456",
            data={"task_id": "task-3", "completed_at": "2025-12-29T10:30:00Z"}
        ),
    ]


# Pytest asyncio configuration
pytest_plugins = ("pytest_asyncio",)


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "asyncio: mark test as async (deselect with '-m \"not asyncio\"')"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as unit test"
    )
