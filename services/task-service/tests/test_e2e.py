#!/usr/bin/env python3
# [T019] End-to-End Event-Driven Architecture Tests

import pytest
import json
from src.events import get_event_serializer
from src.dapr.pubsub import Event, EventType, Topic
from src.dapr.cache import get_task_cache_repository
from src.dapr.invalidation import get_invalidation_strategy
from src.dapr.recovery import get_recovery_manager, RecoveryStrategy


@pytest.mark.integration
@pytest.mark.asyncio
class TestEventDrivenFlow:
    """End-to-end tests for complete event-driven workflows"""

    async def test_task_creation_to_cache_flow(
        self,
        cache_repository,
        invalidation_strategy,
        mock_state_client,
    ):
        """Test complete task creation workflow:
        1. Event created
        2. Event serialized and deserialized
        3. Cache invalidated
        4. Cache refreshed
        """
        # Step 1: Create event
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

        # Step 2: Serialize and deserialize
        serializer = get_event_serializer()
        json_str = serializer.serialize(event)
        deserialized_event = serializer.deserialize(json_str)

        assert deserialized_event.event_type == EventType.TASK_CREATED
        assert deserialized_event.data["task_id"] == "task-123"

        # Step 3: Handle cache invalidation (write-through for task.created)
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)
        invalidation_result = await invalidation_strategy.handle_event(deserialized_event)

        assert invalidation_result is True

    async def test_task_update_cache_invalidation_recovery_flow(
        self,
        cache_repository,
        invalidation_strategy,
        recovery_manager,
        mock_state_client,
    ):
        """Test task update workflow with cache invalidation and recovery:
        1. Task cached
        2. Task updated event triggers cache invalidation
        3. User retrieves task with recovery strategy
        4. Recovery strategy fetches from database
        """
        task_data = {"id": "task-123", "title": "Original", "status": "open"}
        updated_task_data = {"id": "task-123", "title": "Updated", "status": "completed"}

        # Step 1: Cache initial task
        mock_state_client.save_state.return_value = True
        await cache_repository.cache_task("task-123", task_data)

        # Step 2: Handle update event
        update_event = Event(
            event_type=EventType.TASK_UPDATED,
            aggregate_id="task-123",
            user_id="user456",
            data={"task_id": "task-123", "updated_fields": {"status": "completed"}}
        )

        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)
        await invalidation_strategy.handle_event(update_event)

        # Step 3: Retrieve updated task with recovery strategy
        async def fetch_from_db(task_id):
            return updated_task_data

        cache_repository.get_cached_task = pytest.AsyncMock(return_value=None)  # Cache miss
        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is True
        assert result.data == updated_task_data
        assert result.source == "database"

    async def test_batch_event_processing_with_cache_updates(
        self,
        cache_repository,
        invalidation_strategy,
        sample_events,
    ):
        """Test processing multiple events with cache updates"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        # Process batch of events
        results = await invalidation_strategy.handle_batch_events(sample_events)

        # All events should have been processed
        assert len(results) == len(sample_events)
        assert all(isinstance(r, bool) for r in results.values())

    async def test_cache_recovery_after_failure(
        self,
        cache_repository,
        recovery_manager,
        mock_state_client,
    ):
        """Test cache recovery when both cache and DB initially unavailable"""
        user_id = "user456"
        user_tasks = [
            {"id": "task-1", "title": "Task 1"},
            {"id": "task-2", "title": "Task 2"},
        ]

        # Setup recovery
        cache_repository.bulk_cache_tasks = pytest.AsyncMock(return_value=True)

        async def fetch_user_tasks(uid):
            return user_tasks

        # Recover from cache loss
        recovery_result = await recovery_manager.recover_from_cache_loss(
            user_id,
            fetch_user_tasks,
        )

        assert recovery_result is True
        cache_repository.bulk_cache_tasks.assert_called_once()

    async def test_consistency_check_and_sync(
        self,
        cache_repository,
        recovery_manager,
        mock_state_client,
    ):
        """Test cache-database consistency checking and synchronization"""
        # Setup inconsistent state
        cached_task = {"id": "task-123", "title": "Stale"}
        db_task = {"id": "task-123", "title": "Fresh"}

        cache_repository.get_cached_task = pytest.AsyncMock(return_value=cached_task)
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        async def fetch_from_db(task_id):
            return db_task

        # Check consistency
        check = await recovery_manager.check_consistency("task-123", fetch_from_db)

        assert check["consistent"] is False

        # Sync cache from DB
        sync_result = await recovery_manager.sync_cache_with_db("task-123", fetch_from_db)

        assert sync_result is True
        cache_repository.cache_task.assert_called()


@pytest.mark.integration
@pytest.mark.asyncio
class TestMultiEventScenarios:
    """Complex multi-event scenarios"""

    async def test_rapid_task_updates_invalidation(
        self,
        cache_repository,
        invalidation_strategy,
    ):
        """Test handling rapid successive task updates"""
        task_id = "task-123"
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        # Simulate rapid updates
        events = [
            Event(
                EventType.TASK_UPDATED,
                task_id,
                "user456",
                {"task_id": task_id, "updated_fields": {"title": f"Updated {i}"}}
            )
            for i in range(5)
        ]

        results = await invalidation_strategy.handle_batch_events(events)

        # All invalidations should succeed
        assert len(results) == 5
        assert cache_repository.invalidate_task_cache.call_count >= 5

    async def test_concurrent_reads_with_cache(
        self,
        cache_repository,
        mock_state_client,
    ):
        """Test concurrent read operations with cache"""
        import asyncio

        task_data = {"id": "task-123", "title": "Test"}
        cached_item = {
            "value": task_data,
            "expires_at": "2025-12-29T11:00:00Z",
        }
        mock_state_client.get_state.return_value = cached_item

        # Simulate concurrent reads
        async def read_task():
            return await cache_repository.get_cached_task("task-123")

        results = await asyncio.gather(*[read_task() for _ in range(5)])

        # All reads should succeed
        assert all(r == task_data for r in results)
        assert cache_repository.cache_hits >= 5

    async def test_cache_miss_and_database_fallback(
        self,
        recovery_manager,
        cache_repository,
        mock_state_client,
    ):
        """Test fallback to database on cache miss"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=None)

        db_task = {"id": "task-123", "title": "From DB"}

        async def fetch_from_db(task_id):
            return db_task

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is True
        assert result.source == "database"
        assert result.data == db_task

    async def test_partial_cache_invalidation_success(
        self,
        cache_repository,
        invalidation_strategy,
    ):
        """Test partial success in batch cache invalidation"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(
            side_effect=[True, False, True]  # Success, fail, success
        )

        events = [
            Event(EventType.TASK_UPDATED, f"task-{i}", "user456", {"task_id": f"task-{i}"})
            for i in range(1, 4)
        ]

        results = await invalidation_strategy.handle_batch_events(events)

        # Should record results accurately
        success_count = sum(1 for v in results.values() if v)
        assert success_count >= 2


@pytest.mark.integration
@pytest.mark.asyncio
class TestErrorRecovery:
    """Error handling and recovery scenarios"""

    async def test_cache_client_error_recovery(
        self,
        cache_repository,
        recovery_manager,
        mock_state_client,
    ):
        """Test recovery when cache client fails"""
        mock_state_client.get_state.side_effect = Exception("Connection timeout")

        cache_repository.get_cached_task = pytest.AsyncMock(
            side_effect=Exception("Cache error")
        )

        db_task = {"id": "task-123", "title": "From DB"}

        async def fetch_from_db(task_id):
            return db_task

        # Should fail over to database
        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.DB_FIRST,
        )

        assert result.success is True
        assert result.source == "database"

    async def test_serialization_error_handling(
        self,
    ):
        """Test handling of serialization errors"""
        serializer = get_event_serializer()

        # Invalid JSON
        with pytest.raises(ValueError, match="Invalid JSON"):
            serializer.deserialize("{invalid}")

        # Missing required fields
        invalid_event = {
            "event_id": "550e8400-e29b-41d4-a716-446655440000",
            # Missing event_type, timestamp, etc.
        }

        assert serializer.validate(invalid_event) is False

    async def test_recovery_strategy_fallthrough(
        self,
        recovery_manager,
        cache_repository,
    ):
        """Test recovery strategy fallthrough on all failures"""
        # Both cache and DB fail
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=None)

        async def fetch_from_db(task_id):
            raise Exception("Database unavailable")

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is False
        assert result.error is not None


@pytest.mark.integration
class TestEventSchemaCompliance:
    """Tests for event schema compliance"""

    def test_event_schema_validation_required_fields(self, sample_event_dict):
        """Test that all required fields are validated"""
        serializer = get_event_serializer()

        # Original should be valid
        assert serializer.validate(sample_event_dict) is True

        # Remove each required field and test
        required_fields = ["event_id", "event_type", "version", "timestamp", "aggregate_id", "user_id", "data"]

        for field in required_fields:
            modified = sample_event_dict.copy()
            del modified[field]
            assert serializer.validate(modified) is False, f"Should fail without {field}"

    def test_event_field_constraints(self, sample_event_dict):
        """Test event field constraints and patterns"""
        serializer = get_event_serializer()

        # Invalid UUID
        sample_event_dict["event_id"] = "not-a-uuid"
        assert serializer.validate(sample_event_dict) is False

        # Invalid version format
        sample_event_dict["event_id"] = "550e8400-e29b-41d4-a716-446655440000"
        sample_event_dict["version"] = "invalid"
        assert serializer.validate(sample_event_dict) is False

        # Invalid event type
        sample_event_dict["version"] = "1.0"
        sample_event_dict["event_type"] = "invalid.event"
        assert serializer.validate(sample_event_dict) is False

    def test_event_payload_validation(self, sample_event_dict):
        """Test event payload specific validation"""
        serializer = get_event_serializer()

        # Valid payload for task.created
        assert serializer.validate(sample_event_dict) is True

        # Invalid payload (missing task_id)
        sample_event_dict["data"] = {"title": "Task without ID"}
        assert serializer.validate(sample_event_dict) is False
