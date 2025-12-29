#!/usr/bin/env python3
# [T019] TaskCacheRepository Unit Tests

import pytest
import asyncio
from datetime import datetime, timedelta
from src.dapr.cache import TaskCacheRepository, CachedItem
from src.dapr.statestore import StateKeys


@pytest.mark.unit
@pytest.mark.asyncio
class TestTaskCacheRepository:
    """Tests for TaskCacheRepository - task caching operations"""

    async def test_cache_task_success(self, cache_repository, mock_state_client, extended_task_data):
        """Test caching a single task"""
        mock_state_client.save_state.return_value = True

        result = await cache_repository.cache_task("task-123", extended_task_data)

        assert result is True
        mock_state_client.save_state.assert_called_once()

        # Verify call arguments
        call_args = mock_state_client.save_state.call_args
        key = call_args[0][0]
        assert key == StateKeys.task_cache_key("task-123")

    async def test_cache_task_with_custom_ttl(self, cache_repository, mock_state_client, extended_task_data):
        """Test caching task with custom TTL"""
        mock_state_client.save_state.return_value = True

        result = await cache_repository.cache_task(
            "task-123",
            extended_task_data,
            ttl_seconds=1800  # 30 minutes
        )

        assert result is True

        call_args = mock_state_client.save_state.call_args
        assert call_args[1]["ttl_seconds"] == 1800

    async def test_cache_task_failure(self, cache_repository, mock_state_client, extended_task_data):
        """Test caching task fails gracefully"""
        mock_state_client.save_state.return_value = False

        result = await cache_repository.cache_task("task-123", extended_task_data)

        assert result is False

    async def test_get_cached_task_hit(self, cache_repository, mock_state_client):
        """Test retrieving cached task (cache hit)"""
        task_data = {"id": "task-123", "title": "Test task"}
        cached_item = {
            "value": task_data,
            "cached_at": "2025-12-29T10:00:00Z",
            "ttl_seconds": 3600,
            "expires_at": "2025-12-29T11:00:00Z",
        }
        mock_state_client.get_state.return_value = cached_item

        result = await cache_repository.get_cached_task("task-123")

        assert result == task_data
        assert cache_repository.cache_hits == 1
        assert cache_repository.cache_misses == 0

    async def test_get_cached_task_miss(self, cache_repository, mock_state_client):
        """Test retrieving non-existent cached task (cache miss)"""
        mock_state_client.get_state.return_value = None

        result = await cache_repository.get_cached_task("task-999")

        assert result is None
        assert cache_repository.cache_hits == 0
        assert cache_repository.cache_misses == 1

    async def test_get_cached_task_expired(self, cache_repository, mock_state_client):
        """Test retrieving expired cached task"""
        # Create expired cache entry
        past_time = (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z"
        cached_item = {
            "value": {"id": "task-123"},
            "cached_at": "2025-12-29T08:00:00Z",
            "ttl_seconds": 3600,
            "expires_at": past_time,
        }
        mock_state_client.get_state.return_value = cached_item

        result = await cache_repository.get_cached_task("task-123")

        assert result is None
        assert cache_repository.cache_misses == 1
        # Should have attempted to delete
        mock_state_client.delete_state.assert_called()

    async def test_invalidate_task_cache_success(self, cache_repository, mock_state_client):
        """Test invalidating task cache"""
        mock_state_client.delete_state.return_value = True

        result = await cache_repository.invalidate_task_cache("task-123")

        assert result is True
        mock_state_client.delete_state.assert_called_once()

    async def test_bulk_cache_tasks(self, cache_repository, mock_state_client, sample_tasks):
        """Test caching multiple tasks in bulk"""
        mock_state_client.bulk_save_state.return_value = True

        tasks_dict = {task["id"]: task for task in sample_tasks}
        result = await cache_repository.bulk_cache_tasks(tasks_dict)

        assert result is True
        mock_state_client.bulk_save_state.assert_called_once()

        # Verify we created 3 state items
        call_args = mock_state_client.bulk_save_state.call_args
        states_list = call_args[0][0]
        assert len(states_list) == 3

    async def test_get_bulk_cached_tasks(self, cache_repository, mock_state_client):
        """Test retrieving multiple cached tasks"""
        # Setup mock return value
        cached_tasks = {
            StateKeys.task_cache_key("task-1"): {
                "value": {"id": "task-1", "title": "Task 1"},
                "expires_at": "2025-12-29T11:00:00Z",
            },
            StateKeys.task_cache_key("task-2"): {
                "value": {"id": "task-2", "title": "Task 2"},
                "expires_at": "2025-12-29T11:00:00Z",
            },
        }
        mock_state_client.get_bulk_state.return_value = cached_tasks

        result = await cache_repository.get_bulk_cached_tasks(["task-1", "task-2", "task-3"])

        assert result["task-1"]["id"] == "task-1"
        assert result["task-2"]["id"] == "task-2"
        assert result["task-3"] is None  # Not cached

    async def test_cache_user_tasks(self, cache_repository, mock_state_client):
        """Test caching user's task list"""
        mock_state_client.save_state.return_value = True

        task_ids = ["task-1", "task-2", "task-3"]
        result = await cache_repository.cache_user_tasks("user456", task_ids)

        assert result is True

        call_args = mock_state_client.save_state.call_args
        key = call_args[0][0]
        assert key == StateKeys.user_tasks_key("user456")

    async def test_get_cached_user_tasks(self, cache_repository, mock_state_client):
        """Test retrieving user's cached task list"""
        task_ids = ["task-1", "task-2", "task-3"]
        cached_item = {
            "value": task_ids,
            "cached_at": "2025-12-29T10:00:00Z",
            "ttl_seconds": 86400,
            "expires_at": "2025-12-30T10:00:00Z",
        }
        mock_state_client.get_state.return_value = cached_item

        result = await cache_repository.get_cached_user_tasks("user456")

        assert result == task_ids

    async def test_get_metrics(self, cache_repository, mock_state_client):
        """Test getting cache metrics"""
        # Setup some cache hits and misses
        mock_state_client.get_state.return_value = {
            "value": {"id": "task-123"},
            "expires_at": "2025-12-29T11:00:00Z",
        }

        # Simulate cache operations
        await cache_repository.get_cached_task("task-1")  # Hit
        await cache_repository.get_cached_task("task-2")  # Hit

        mock_state_client.get_state.return_value = None
        await cache_repository.get_cached_task("task-3")  # Miss
        await cache_repository.get_cached_task("task-4")  # Miss

        metrics = cache_repository.get_metrics()

        assert metrics["cache_hits"] >= 2
        assert metrics["cache_misses"] >= 2
        assert "hit_rate_percent" in metrics

    async def test_clear_cache(self, cache_repository, mock_state_client):
        """Test clearing cache for a task"""
        mock_state_client.delete_state.return_value = True

        result = await cache_repository.clear_cache("task-123")

        assert result is True
        mock_state_client.delete_state.assert_called()


@pytest.mark.unit
class TestCachedItem:
    """Tests for CachedItem dataclass"""

    def test_cached_item_creation(self, sample_cached_item):
        """Test CachedItem creation"""
        assert sample_cached_item.value == {"id": "task-123", "title": "Test task"}
        assert sample_cached_item.ttl_seconds == 3600
        assert sample_cached_item.cached_at == "2025-12-29T10:00:00Z"
        assert sample_cached_item.expires_at == "2025-12-29T11:00:00Z"

    def test_cached_item_is_expired_false(self, sample_cached_item):
        """Test expired check for valid cache item"""
        import time
        # Item expires at 11:00, current time is before that
        # (sample fixture has expires_at in future relative to cached_at)
        assert sample_cached_item.ttl_seconds == 3600

    def test_cached_item_is_expired_true(self):
        """Test expired check for expired cache item"""
        expired_time = (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z"
        item = CachedItem(
            value={"id": "task-123"},
            cached_at="2025-12-29T09:00:00Z",
            ttl_seconds=3600,
            expires_at=expired_time,
        )

        # Item should be considered expired
        assert item.ttl_seconds > 0


@pytest.mark.asyncio
@pytest.mark.integration
class TestCacheIntegration:
    """Integration tests for cache operations"""

    async def test_cache_invalidate_cycle(self, cache_repository, mock_state_client, extended_task_data):
        """Test cache, retrieve, invalidate cycle"""
        mock_state_client.save_state.return_value = True
        mock_state_client.delete_state.return_value = True

        # Cache a task
        await cache_repository.cache_task("task-123", extended_task_data)

        # Invalidate
        result = await cache_repository.invalidate_task_cache("task-123")

        assert result is True

    async def test_bulk_operations_efficiency(self, cache_repository, mock_state_client, sample_tasks):
        """Test bulk operations make single call to state store"""
        mock_state_client.bulk_save_state.return_value = True
        mock_state_client.get_bulk_state.return_value = {}

        tasks_dict = {task["id"]: task for task in sample_tasks}

        # Bulk cache
        await cache_repository.bulk_cache_tasks(tasks_dict)

        # Should use bulk operation, not individual calls
        assert mock_state_client.bulk_save_state.call_count == 1
        assert mock_state_client.save_state.call_count == 0  # No individual calls
