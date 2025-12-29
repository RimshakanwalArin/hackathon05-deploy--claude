#!/usr/bin/env python3
# [T018] State Recovery and Resilience
# Patterns for state synchronization, recovery, and resilience

import logging
from enum import Enum
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass

from src.dapr.cache import TaskCacheRepository
from src.dapr.statestore import DaprStateStoreClient, StateKeys

logger = logging.getLogger(__name__)


class RecoveryStrategy(Enum):
    """State recovery strategies"""
    CACHE_FIRST = "cache_first"          # Try cache, fall back to DB
    DB_FIRST = "db_first"                # Try DB, fall back to cache
    DUAL_CHECK = "dual_check"            # Check both, ensure consistency
    BYPASS_CACHE = "bypass_cache"        # Skip cache entirely


@dataclass
class SyncResult:
    """Result of a state synchronization operation"""
    success: bool
    source: str  # "cache" or "database"
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: Optional[str] = None


class StateRecoveryManager:
    """
    Manages state synchronization, recovery, and resilience patterns.

    Provides:
    - Multi-strategy data retrieval with fallbacks
    - Cache-database consistency checks
    - Automatic recovery procedures
    - Circuit breaker patterns
    """

    def __init__(
        self,
        cache_repo: TaskCacheRepository,
        state_client: DaprStateStoreClient,
    ):
        """
        Initialize recovery manager.

        Args:
            cache_repo: TaskCacheRepository instance
            state_client: DaprStateStoreClient instance
        """
        self.cache_repo = cache_repo
        self.state_client = state_client
        self.recovery_attempts = {}
        self.circuit_breaker_state = {}  # Track service health

    async def get_task_with_recovery(
        self,
        task_id: str,
        fetch_from_db: Callable,  # Async function to fetch from database
        strategy: RecoveryStrategy = RecoveryStrategy.CACHE_FIRST,
    ) -> SyncResult:
        """
        Retrieve task with automatic fallback strategy.

        Args:
            task_id: Task identifier
            fetch_from_db: Async function to fetch from database
            strategy: Recovery strategy to use

        Returns:
            SyncResult with data and source information
        """
        try:
            if strategy == RecoveryStrategy.CACHE_FIRST:
                return await self._cache_first_strategy(task_id, fetch_from_db)

            elif strategy == RecoveryStrategy.DB_FIRST:
                return await self._db_first_strategy(task_id, fetch_from_db)

            elif strategy == RecoveryStrategy.DUAL_CHECK:
                return await self._dual_check_strategy(task_id, fetch_from_db)

            elif strategy == RecoveryStrategy.BYPASS_CACHE:
                return await self._bypass_cache_strategy(task_id, fetch_from_db)

        except Exception as e:
            logger.error(f"Recovery failed for task {task_id}: {e}", exc_info=True)
            return SyncResult(
                success=False,
                source="none",
                error=str(e),
            )

    async def _cache_first_strategy(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> SyncResult:
        """Try cache first, fall back to database."""
        # Check cache
        cached = await self.cache_repo.get_cached_task(task_id)
        if cached:
            logger.debug(f"Retrieved task {task_id} from cache")
            return SyncResult(
                success=True,
                source="cache",
                data=cached,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )

        # Cache miss, fetch from database
        logger.debug(f"Cache miss for {task_id}, fetching from database")
        try:
            db_data = await fetch_from_db(task_id)
            if db_data:
                # Update cache for next time
                await self.cache_repo.cache_task(task_id, db_data)

            return SyncResult(
                success=db_data is not None,
                source="database",
                data=db_data,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )
        except Exception as e:
            logger.error(f"Database fetch failed for {task_id}: {e}")
            return SyncResult(
                success=False,
                source="database",
                error=str(e),
            )

    async def _db_first_strategy(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> SyncResult:
        """Try database first, fall back to cache."""
        try:
            db_data = await fetch_from_db(task_id)
            if db_data:
                # Update cache
                await self.cache_repo.cache_task(task_id, db_data)

            return SyncResult(
                success=db_data is not None,
                source="database",
                data=db_data,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )
        except Exception as e:
            logger.warning(f"Database fetch failed for {task_id}: {e}, trying cache")

            # Fall back to cache
            cached = await self.cache_repo.get_cached_task(task_id)
            if cached:
                return SyncResult(
                    success=True,
                    source="cache",
                    data=cached,
                    timestamp=datetime.utcnow().isoformat() + "Z",
                )

            return SyncResult(
                success=False,
                source="none",
                error=f"Database error: {str(e)}, cache miss",
            )

    async def _dual_check_strategy(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> SyncResult:
        """Check both cache and database for consistency."""
        cached = await self.cache_repo.get_cached_task(task_id)

        try:
            db_data = await fetch_from_db(task_id)
        except Exception as e:
            logger.warning(f"Database fetch failed: {e}")
            db_data = None

        # Determine which to use
        if db_data:
            # Update cache if different
            if cached != db_data:
                logger.warning(f"Cache/DB mismatch for {task_id}, updating cache")
                await self.cache_repo.cache_task(task_id, db_data)

            return SyncResult(
                success=True,
                source="database",
                data=db_data,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )

        elif cached:
            logger.warning(f"Using stale cache for {task_id} (DB unavailable)")
            return SyncResult(
                success=True,
                source="cache",
                data=cached,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )

        else:
            return SyncResult(
                success=False,
                source="none",
                error="Data not found in cache or database",
            )

    async def _bypass_cache_strategy(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> SyncResult:
        """Bypass cache, always fetch from database."""
        try:
            db_data = await fetch_from_db(task_id)

            # Update cache for future use
            if db_data:
                await self.cache_repo.cache_task(task_id, db_data)

            return SyncResult(
                success=db_data is not None,
                source="database",
                data=db_data,
                timestamp=datetime.utcnow().isoformat() + "Z",
            )
        except Exception as e:
            logger.error(f"Database fetch failed for {task_id}: {e}")
            return SyncResult(
                success=False,
                source="database",
                error=str(e),
            )

    async def sync_cache_with_db(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> bool:
        """
        Synchronize cache with database (cache <- db).

        Args:
            task_id: Task identifier
            fetch_from_db: Async function to fetch from database

        Returns:
            True if synchronization successful
        """
        try:
            logger.debug(f"Syncing cache for {task_id} from database")

            # Fetch from database
            db_data = await fetch_from_db(task_id)

            if db_data:
                # Update cache
                success = await self.cache_repo.cache_task(task_id, db_data)
                if success:
                    logger.debug(f"Cache synced for {task_id}")
                return success
            else:
                # Task not in database, clear cache
                return await self.cache_repo.invalidate_task_cache(task_id)

        except Exception as e:
            logger.error(f"Sync failed for {task_id}: {e}", exc_info=True)
            return False

    async def recover_from_cache_loss(
        self,
        user_id: str,
        fetch_user_tasks: Callable,
    ) -> bool:
        """
        Recover user's cache from database after cache loss.

        Args:
            user_id: User identifier
            fetch_user_tasks: Async function to fetch all user tasks

        Returns:
            True if recovery successful
        """
        try:
            logger.info(f"Recovering cache for user {user_id}")

            # Fetch all user tasks from database
            user_tasks = await fetch_user_tasks(user_id)

            if not user_tasks:
                logger.warning(f"No tasks found for user {user_id}")
                return False

            # Extract task IDs and cache data
            tasks_to_cache = {}
            for task in user_tasks:
                task_id = task.get("id")
                if task_id:
                    tasks_to_cache[task_id] = task

            # Bulk cache tasks
            if tasks_to_cache:
                success = await self.cache_repo.bulk_cache_tasks(tasks_to_cache)
                if success:
                    logger.info(f"Recovered {len(tasks_to_cache)} tasks for user {user_id}")
                return success

            return False

        except Exception as e:
            logger.error(f"Cache recovery failed for user {user_id}: {e}", exc_info=True)
            return False

    async def check_consistency(
        self,
        task_id: str,
        fetch_from_db: Callable,
    ) -> Dict[str, Any]:
        """
        Check consistency between cache and database.

        Args:
            task_id: Task identifier
            fetch_from_db: Async function to fetch from database

        Returns:
            Dictionary with consistency check results
        """
        try:
            cached = await self.cache_repo.get_cached_task(task_id)

            try:
                db_data = await fetch_from_db(task_id)
            except Exception as e:
                logger.warning(f"DB check failed: {e}")
                db_data = None

            consistent = cached == db_data

            return {
                "task_id": task_id,
                "consistent": consistent,
                "cached": cached is not None,
                "in_database": db_data is not None,
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }

        except Exception as e:
            logger.error(f"Consistency check failed: {e}", exc_info=True)
            return {
                "task_id": task_id,
                "consistent": False,
                "error": str(e),
            }

    def record_recovery_attempt(self, task_id: str, success: bool) -> None:
        """Record a recovery attempt for monitoring."""
        if task_id not in self.recovery_attempts:
            self.recovery_attempts[task_id] = []

        self.recovery_attempts[task_id].append({
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "success": success,
        })

        # Keep only last 100 attempts per task
        if len(self.recovery_attempts[task_id]) > 100:
            self.recovery_attempts[task_id] = self.recovery_attempts[task_id][-100:]

    def get_recovery_stats(self, task_id: Optional[str] = None) -> Dict[str, Any]:
        """Get recovery statistics."""
        if task_id:
            attempts = self.recovery_attempts.get(task_id, [])
            success_count = sum(1 for a in attempts if a["success"])
            return {
                "task_id": task_id,
                "total_attempts": len(attempts),
                "success_count": success_count,
                "failure_count": len(attempts) - success_count,
                "success_rate": (success_count / len(attempts) * 100) if attempts else 0,
            }

        # All tasks
        stats = {}
        for task_id, attempts in self.recovery_attempts.items():
            success_count = sum(1 for a in attempts if a["success"])
            stats[task_id] = {
                "total_attempts": len(attempts),
                "success_count": success_count,
                "failure_count": len(attempts) - success_count,
                "success_rate": (success_count / len(attempts) * 100) if attempts else 0,
            }

        return stats


# Singleton instance
_recovery_manager_instance: Optional[StateRecoveryManager] = None


def get_recovery_manager(
    cache_repo: Optional[TaskCacheRepository] = None,
    state_client: Optional[DaprStateStoreClient] = None,
) -> StateRecoveryManager:
    """Get or create StateRecoveryManager singleton."""
    global _recovery_manager_instance
    if _recovery_manager_instance is None:
        from src.dapr.cache import get_task_cache_repository
        from src.dapr.statestore import get_state_client

        repo = cache_repo or get_task_cache_repository()
        client = state_client or get_state_client()
        _recovery_manager_instance = StateRecoveryManager(repo, client)

    return _recovery_manager_instance
