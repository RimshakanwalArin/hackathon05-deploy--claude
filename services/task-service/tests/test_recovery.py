#!/usr/bin/env python3
# [T019] StateRecoveryManager Resilience Tests

import pytest
from src.dapr.recovery import StateRecoveryManager, RecoveryStrategy, SyncResult


@pytest.mark.unit
@pytest.mark.asyncio
class TestStateRecoveryManager:
    """Tests for StateRecoveryManager - recovery strategies and resilience"""

    async def test_cache_first_strategy_cache_hit(self, recovery_manager, cache_repository, mock_state_client):
        """Test CACHE_FIRST strategy with cache hit"""
        # Mock cache hit
        cache_repository.get_cached_task = pytest.AsyncMock(return_value={"id": "task-123"})

        async def fetch_from_db(task_id):
            return None  # Should not be called

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is True
        assert result.source == "cache"
        assert result.data == {"id": "task-123"}

    async def test_cache_first_strategy_cache_miss(self, recovery_manager, cache_repository, mock_state_client):
        """Test CACHE_FIRST strategy with cache miss, DB hit"""
        # Mock cache miss
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=None)

        db_data = {"id": "task-123", "title": "Test task"}

        async def fetch_from_db(task_id):
            return db_data

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is True
        assert result.source == "database"
        assert result.data == db_data
        # Should have updated cache
        mock_state_client.save_state.assert_called()

    async def test_cache_first_strategy_both_miss(self, recovery_manager, cache_repository, mock_state_client):
        """Test CACHE_FIRST strategy with both cache and DB miss"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=None)

        async def fetch_from_db(task_id):
            return None

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.CACHE_FIRST,
        )

        assert result.success is False
        assert result.source == "database"

    async def test_db_first_strategy_db_hit(self, recovery_manager, cache_repository, mock_state_client):
        """Test DB_FIRST strategy with DB hit"""
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        db_data = {"id": "task-123", "title": "Test task"}

        async def fetch_from_db(task_id):
            return db_data

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.DB_FIRST,
        )

        assert result.success is True
        assert result.source == "database"
        assert result.data == db_data

    async def test_db_first_strategy_db_error_cache_hit(self, recovery_manager, cache_repository, mock_state_client):
        """Test DB_FIRST strategy with DB error, falls back to cache"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value={"id": "task-123"})

        async def fetch_from_db(task_id):
            raise Exception("Database connection failed")

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.DB_FIRST,
        )

        assert result.success is True
        assert result.source == "cache"
        assert result.data == {"id": "task-123"}

    async def test_dual_check_strategy_consistent(self, recovery_manager, cache_repository, mock_state_client):
        """Test DUAL_CHECK strategy with consistent cache and DB"""
        task_data = {"id": "task-123", "title": "Test task"}
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=task_data)

        async def fetch_from_db(task_id):
            return task_data

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.DUAL_CHECK,
        )

        assert result.success is True
        assert result.source == "database"
        # Should not update cache since they're already consistent
        mock_state_client.save_state.assert_not_called()

    async def test_dual_check_strategy_inconsistent(self, recovery_manager, cache_repository, mock_state_client):
        """Test DUAL_CHECK strategy with inconsistent cache and DB"""
        cached_data = {"id": "task-123", "title": "Old title"}
        db_data = {"id": "task-123", "title": "New title"}

        cache_repository.get_cached_task = pytest.AsyncMock(return_value=cached_data)
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        async def fetch_from_db(task_id):
            return db_data

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.DUAL_CHECK,
        )

        assert result.success is True
        assert result.source == "database"
        assert result.data == db_data
        # Should have updated cache
        cache_repository.cache_task.assert_called()

    async def test_bypass_cache_strategy(self, recovery_manager, cache_repository, mock_state_client):
        """Test BYPASS_CACHE strategy"""
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        db_data = {"id": "task-123", "title": "Test task"}

        async def fetch_from_db(task_id):
            return db_data

        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_from_db,
            strategy=RecoveryStrategy.BYPASS_CACHE,
        )

        assert result.success is True
        assert result.source == "database"
        assert result.data == db_data

    async def test_sync_cache_with_db(self, recovery_manager, cache_repository, mock_state_client):
        """Test synchronizing cache from database"""
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        db_data = {"id": "task-123", "title": "Test task"}

        async def fetch_from_db(task_id):
            return db_data

        result = await recovery_manager.sync_cache_with_db(
            "task-123",
            fetch_from_db,
        )

        assert result is True
        cache_repository.cache_task.assert_called_once()

    async def test_sync_cache_task_not_in_db(self, recovery_manager, cache_repository, mock_state_client):
        """Test sync when task doesn't exist in DB (should clear cache)"""
        cache_repository.invalidate_task_cache = pytest.AsyncMock(return_value=True)

        async def fetch_from_db(task_id):
            return None

        result = await recovery_manager.sync_cache_with_db(
            "task-123",
            fetch_from_db,
        )

        assert result is True
        cache_repository.invalidate_task_cache.assert_called_once()

    async def test_recover_from_cache_loss(self, recovery_manager, cache_repository, mock_state_client):
        """Test bulk recovery after cache loss"""
        cache_repository.bulk_cache_tasks = pytest.AsyncMock(return_value=True)

        user_tasks = [
            {"id": "task-1", "title": "Task 1"},
            {"id": "task-2", "title": "Task 2"},
            {"id": "task-3", "title": "Task 3"},
        ]

        async def fetch_user_tasks(user_id):
            return user_tasks

        result = await recovery_manager.recover_from_cache_loss(
            "user456",
            fetch_user_tasks,
        )

        assert result is True
        cache_repository.bulk_cache_tasks.assert_called_once()

        # Verify it cached the right tasks
        call_args = cache_repository.bulk_cache_tasks.call_args
        tasks_dict = call_args[0][0]
        assert len(tasks_dict) == 3

    async def test_check_consistency_consistent(self, recovery_manager, cache_repository, mock_state_client):
        """Test consistency check - data matches"""
        task_data = {"id": "task-123", "title": "Test task"}
        cache_repository.get_cached_task = pytest.AsyncMock(return_value=task_data)

        async def fetch_from_db(task_id):
            return task_data

        result = await recovery_manager.check_consistency(
            "task-123",
            fetch_from_db,
        )

        assert result["consistent"] is True
        assert result["cached"] is True
        assert result["in_database"] is True

    async def test_check_consistency_inconsistent(self, recovery_manager, cache_repository, mock_state_client):
        """Test consistency check - data differs"""
        cache_repository.get_cached_task = pytest.AsyncMock(
            return_value={"id": "task-123", "title": "Old"}
        )

        async def fetch_from_db(task_id):
            return {"id": "task-123", "title": "New"}

        result = await recovery_manager.check_consistency(
            "task-123",
            fetch_from_db,
        )

        assert result["consistent"] is False

    async def test_record_recovery_attempt(self, recovery_manager):
        """Test recording recovery attempts"""
        recovery_manager.record_recovery_attempt("task-123", success=True)
        recovery_manager.record_recovery_attempt("task-123", success=False)

        stats = recovery_manager.get_recovery_stats("task-123")

        assert stats["total_attempts"] == 2
        assert stats["success_count"] == 1
        assert stats["failure_count"] == 1

    async def test_recovery_statistics(self, recovery_manager):
        """Test recovery statistics collection"""
        for i in range(10):
            success = i % 2 == 0  # Alternate success/failure
            recovery_manager.record_recovery_attempt("task-123", success)

        stats = recovery_manager.get_recovery_stats("task-123")

        assert stats["total_attempts"] == 10
        assert stats["success_count"] == 5
        assert stats["failure_count"] == 5
        assert stats["success_rate"] == 50.0


@pytest.mark.unit
class TestSyncResult:
    """Tests for SyncResult dataclass"""

    def test_sync_result_success(self):
        """Test SyncResult with successful operation"""
        result = SyncResult(
            success=True,
            source="cache",
            data={"id": "task-123"},
            timestamp="2025-12-29T10:00:00Z",
        )

        assert result.success is True
        assert result.source == "cache"
        assert result.data["id"] == "task-123"

    def test_sync_result_failure(self):
        """Test SyncResult with failed operation"""
        result = SyncResult(
            success=False,
            source="none",
            error="Database connection failed",
        )

        assert result.success is False
        assert result.error == "Database connection failed"


@pytest.mark.asyncio
@pytest.mark.integration
class TestRecoveryIntegration:
    """Integration tests for recovery strategies"""

    async def test_multi_strategy_fallback(self, recovery_manager, cache_repository, mock_state_client):
        """Test multiple strategies provide fallback protection"""
        cache_repository.get_cached_task = pytest.AsyncMock(return_value={"id": "task-123", "cached": True})

        async def failing_fetch(task_id):
            raise Exception("DB unavailable")

        # DB_FIRST should fail over to cache
        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            failing_fetch,
            strategy=RecoveryStrategy.DB_FIRST,
        )

        assert result.success is True
        assert result.source == "cache"

    async def test_recovery_maintains_consistency(self, recovery_manager, cache_repository, mock_state_client):
        """Test that recovery maintains cache-DB consistency"""
        old_data = {"id": "task-123", "title": "Old"}
        new_data = {"id": "task-123", "title": "New"}

        cache_repository.get_cached_task = pytest.AsyncMock(return_value=old_data)
        cache_repository.cache_task = pytest.AsyncMock(return_value=True)

        async def fetch_new_data(task_id):
            return new_data

        # DUAL_CHECK should detect and fix inconsistency
        result = await recovery_manager.get_task_with_recovery(
            "task-123",
            fetch_new_data,
            strategy=RecoveryStrategy.DUAL_CHECK,
        )

        assert result.data == new_data
        cache_repository.cache_task.assert_called()
