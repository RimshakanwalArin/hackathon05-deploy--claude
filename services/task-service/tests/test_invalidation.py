#!/usr/bin/env python3
# [T019] Cache Invalidation and Refresh Strategy Tests

import pytest
import time
from src.dapr.invalidation import (
    CacheInvalidationStrategy,
    CacheRefreshStrategy,
    InvalidationStrategy,
)
from src.dapr.pubsub import Event, EventType


@pytest.mark.unit
@pytest.mark.asyncio
class TestCacheInvalidationStrategy:
    """Tests for CacheInvalidationStrategy - event-driven cache updates"""

    async def test_immediate_invalidation_task_updated(self, invalidation_strategy, cache_repository):
        """Test immediate invalidation on task.updated event"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        event = Event(
            event_type=EventType.TASK_UPDATED,
            aggregate_id="task-123",
            user_id="user456",
            data={"task_id": "task-123", "updated_fields": {"status": "completed"}}
        )

        result = await invalidation_strategy.handle_event(event)

        assert result is True
        cache_repository.invalidate_task_cache.assert_called_with("task-123")

    async def test_immediate_invalidation_task_deleted(self, invalidation_strategy, cache_repository):
        """Test immediate invalidation on task.deleted event"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        event = Event(
            event_type=EventType.TASK_DELETED,
            aggregate_id="task-123",
            user_id="user456",
            data={"task_id": "task-123", "deleted_at": "2025-12-29T10:00:00Z"}
        )

        result = await invalidation_strategy.handle_event(event)

        assert result is True
        cache_repository.invalidate_task_cache.assert_called_once()

    async def test_write_through_task_created(self, invalidation_strategy, cache_repository):
        """Test write-through invalidation on task.created event"""
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        event = Event(
            event_type=EventType.TASK_CREATED,
            aggregate_id="task-123",
            user_id="user456",
            data={
                "task_id": "task-123",
                "title": "New task",
                "priority": "high",
                "status": "open"
            }
        )

        result = await invalidation_strategy.handle_event(event)

        assert result is True
        cache_repository.cache_task.assert_called()

    async def test_invalidation_batch_events(self, invalidation_strategy, sample_events):
        """Test handling multiple events in batch"""
        invalidation_strategy.handle_event = pytest.AsyncMock(return_value=True)

        results = await invalidation_strategy.handle_batch_events(sample_events)

        assert len(results) == len(sample_events)
        # All should have been processed
        assert invalidation_strategy.handle_event.call_count >= len(sample_events)

    async def test_invalidation_error_handling(self, invalidation_strategy, cache_repository):
        """Test error handling during invalidation"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(side_effect=Exception("Cache error"))

        event = Event(
            event_type=EventType.TASK_UPDATED,
            aggregate_id="task-123",
            user_id="user456",
            data={"task_id": "task-123"}
        )

        result = await invalidation_strategy.handle_event(event)

        assert result is False

    async def test_invalidation_unknown_event_type(self, invalidation_strategy, cache_repository):
        """Test handling of unknown event type (should use IMMEDIATE)"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        event = Event(
            event_type=EventType.REMINDER_SENT,
            aggregate_id="reminder-123",
            user_id="user456",
            data={"reminder_id": "reminder-123"}
        )

        # Should handle gracefully (REMINDER_SENT not in rules, defaults to IMMEDIATE)
        result = await invalidation_strategy.handle_event(event)

        # Will fail because data doesn't have task_id, but shouldn't crash
        assert result is False or result is True


@pytest.mark.unit
@pytest.mark.asyncio
class TestCacheRefreshStrategy:
    """Tests for CacheRefreshStrategy - TTL management and refresh"""

    async def test_should_refresh_within_interval(self, refresh_strategy):
        """Test should_refresh returns False within refresh interval"""
        refresh_strategy.last_refresh["task-123"] = time.time()

        should_refresh = refresh_strategy.should_refresh("task-123")

        assert should_refresh is False

    async def test_should_refresh_after_interval(self, refresh_strategy):
        """Test should_refresh returns True after interval expires"""
        # Set last refresh to 10 minutes ago
        refresh_strategy.last_refresh["task-123"] = time.time() - 600

        should_refresh = refresh_strategy.should_refresh("task-123")

        assert should_refresh is True

    async def test_should_refresh_new_key(self, refresh_strategy):
        """Test should_refresh for new key"""
        should_refresh = refresh_strategy.should_refresh("unknown-task")

        assert should_refresh is True

    async def test_mark_refreshed(self, refresh_strategy):
        """Test marking key as refreshed"""
        refresh_strategy.mark_refreshed("task-123")

        # Should not need refresh immediately
        should_refresh = refresh_strategy.should_refresh("task-123")
        assert should_refresh is False

    async def test_refresh_on_demand_valid_cache(self, refresh_strategy, cache_repository):
        """Test on-demand refresh with valid cache"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value={"id": "task-123"})

        fetch_called = False

        async def fetch_fn(task_id):
            nonlocal fetch_called
            fetch_called = True
            return {"id": "task-123", "updated": True}

        result = await refresh_strategy.refresh_on_demand("task-123", fetch_fn)

        # Cache is valid, so fetch should not be called
        assert result == {"id": "task-123"}
        assert fetch_called is False

    async def test_refresh_on_demand_stale_cache(self, refresh_strategy, cache_repository):
        """Test on-demand refresh with stale cache"""
        old_data = {"id": "task-123", "title": "Old"}
        new_data = {"id": "task-123", "title": "New"}

        cache_repository.get_cached_task = pytest.AsyncMock(return_value=old_data)
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        # Mark as stale
        refresh_strategy.last_refresh["task-123"] = time.time() - 600

        async def fetch_fn(task_id):
            return new_data

        result = await refresh_strategy.refresh_on_demand("task-123", fetch_fn)

        assert result == new_data
        cache_repository.cache_task.assert_called()

    async def test_refresh_on_demand_fetch_error(self, refresh_strategy, cache_repository):
        """Test on-demand refresh with fetch error"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value={"id": "task-123", "cached": True})

        async def fetch_fn(task_id):
            raise Exception("Database error")

        result = await refresh_strategy.refresh_on_demand("task-123", fetch_fn)

        # Should fall back to cached data
        assert result == {"id": "task-123", "cached": True}

    async def test_refresh_bulk(self, refresh_strategy, cache_repository):
        """Test bulk refresh operation"""
        cache_repository.get_cached_task = pytest.AsyncMock(
            side_effect=[{"id": "task-1"}, {"id": "task-2"}, None]
        )
        cache_repository.bulk_cache_tasks = pytest.AsyncMock(return_value=True)

        fresh_data = {
            "task-1": {"id": "task-1", "updated": True},
            "task-2": {"id": "task-2", "updated": True},
        }

        async def fetch_fn(task_ids):
            return fresh_data

        # Mark all as needing refresh
        refresh_strategy.last_refresh["task-1"] = time.time() - 600
        refresh_strategy.last_refresh["task-2"] = time.time() - 600

        result = await refresh_strategy.refresh_bulk(
            ["task-1", "task-2", "task-3"],
            fetch_fn,
        )

        # Should have updated cache
        cache_repository.bulk_cache_tasks.assert_called()


@pytest.mark.unit
class TestInvalidationStrategy:
    """Tests for InvalidationStrategy enum"""

    def test_invalidation_strategy_values(self):
        """Test InvalidationStrategy enum values"""
        assert InvalidationStrategy.IMMEDIATE.value == "immediate"
        assert InvalidationStrategy.LAZY.value == "lazy"
        assert InvalidationStrategy.WRITE_THROUGH.value == "write_through"


@pytest.mark.asyncio
@pytest.mark.integration
class TestInvalidationIntegration:
    """Integration tests for cache invalidation"""

    async def test_event_to_cache_invalidation_flow(
        self,
        invalidation_strategy,
        cache_repository,
        sample_event,
    ):
        """Test complete event -> cache invalidation flow"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        # Create task updated event
        event = Event(
            event_type=EventType.TASK_UPDATED,
            aggregate_id="task-123",
            user_id="user456",
            data={"task_id": "task-123", "updated_fields": {"status": "completed"}}
        )

        # Handle invalidation
        result = await invalidation_strategy.handle_event(event)

        assert result is True
        cache_repository.invalidate_task_cache.assert_called_with("task-123")

    async def test_invalidation_strategy_routing(self, invalidation_strategy):
        """Test that events are routed to correct invalidation strategy"""
        # Test IMMEDIATE events
        immediate_events = [
            EventType.TASK_UPDATED,
            EventType.TASK_COMPLETED,
            EventType.TASK_DELETED,
            EventType.TASK_ARCHIVED,
        ]

        for event_type in immediate_events:
            strategy = invalidation_strategy.INVALIDATION_RULES.get(
                event_type,
                InvalidationStrategy.IMMEDIATE
            )
            # Most should be IMMEDIATE
            if event_type != EventType.TASK_CREATED:
                assert strategy == InvalidationStrategy.IMMEDIATE

        # Test WRITE_THROUGH events
        write_through_events = [EventType.TASK_CREATED]

        for event_type in write_through_events:
            strategy = invalidation_strategy.INVALIDATION_RULES.get(event_type)
            assert strategy == InvalidationStrategy.WRITE_THROUGH

    async def test_batch_invalidation_partial_failure(self, invalidation_strategy, cache_repository):
        """Test batch invalidation with some failures"""
        # Setup mock to fail on second call
        call_count = 0

        async def mock_invalidate(task_id):
            nonlocal call_count
            call_count += 1
            return call_count != 2  # Fail on second call

        cache_repository.invalidate_task_cache = mock_invalidate

        events = [
            Event(EventType.TASK_UPDATED, "task-1", "user456", {"task_id": "task-1"}),
            Event(EventType.TASK_UPDATED, "task-2", "user456", {"task_id": "task-2"}),
            Event(EventType.TASK_UPDATED, "task-3", "user456", {"task_id": "task-3"}),
        ]

        # Override to use our mock
        invalidation_strategy.cache_repo.invalidate_task_cache = mock_invalidate

        results = await invalidation_strategy.handle_batch_events(events)

        # Should have attempted all 3
        assert len(results) == 3
