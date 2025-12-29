#!/usr/bin/env python3
# [T018] Cache Invalidation Strategy
# Event-driven cache invalidation and refresh patterns

import logging
from enum import Enum
from typing import Any, Dict, List, Optional

from src.dapr.cache import TaskCacheRepository
from src.dapr.pubsub import Event, EventType

logger = logging.getLogger(__name__)


class InvalidationStrategy(Enum):
    """Cache invalidation strategies"""
    IMMEDIATE = "immediate"      # Invalidate immediately on event
    LAZY = "lazy"                # Mark for lazy revalidation
    WRITE_THROUGH = "write_through"  # Update cache with new value


class CacheInvalidationStrategy:
    """
    Manages cache invalidation in response to events.

    Strategies:
    - IMMEDIATE: Delete from cache immediately
    - LAZY: Mark as stale but keep in cache
    - WRITE_THROUGH: Update cache with new event data
    """

    # Event type to invalidation mapping
    INVALIDATION_RULES = {
        EventType.TASK_CREATED: InvalidationStrategy.WRITE_THROUGH,
        EventType.TASK_UPDATED: InvalidationStrategy.IMMEDIATE,
        EventType.TASK_COMPLETED: InvalidationStrategy.IMMEDIATE,
        EventType.TASK_ARCHIVED: InvalidationStrategy.IMMEDIATE,
        EventType.TASK_DELETED: InvalidationStrategy.IMMEDIATE,
        EventType.TASK_TAGGED: InvalidationStrategy.IMMEDIATE,
        EventType.TASK_UNTAGGED: InvalidationStrategy.IMMEDIATE,
    }

    def __init__(self, cache_repo: TaskCacheRepository):
        """
        Initialize invalidation strategy handler.

        Args:
            cache_repo: TaskCacheRepository instance
        """
        self.cache_repo = cache_repo

    async def handle_event(self, event: Event) -> bool:
        """
        Handle cache invalidation for an event.

        Args:
            event: Event to process

        Returns:
            True if invalidation successful
        """
        try:
            event_type = event.event_type
            data = event.data

            # Get strategy for this event type
            strategy = self.INVALIDATION_RULES.get(
                event_type,
                InvalidationStrategy.IMMEDIATE
            )

            logger.debug(f"Invalidating cache for {event_type.value} with {strategy.value}")

            if strategy == InvalidationStrategy.IMMEDIATE:
                return await self._handle_immediate_invalidation(event_type, data)

            elif strategy == InvalidationStrategy.WRITE_THROUGH:
                return await self._handle_write_through(event_type, data)

            elif strategy == InvalidationStrategy.LAZY:
                return await self._handle_lazy_invalidation(event_type, data)

        except Exception as e:
            logger.error(f"Error handling cache invalidation: {e}", exc_info=True)
            return False

    async def _handle_immediate_invalidation(
        self,
        event_type: EventType,
        data: Dict[str, Any],
    ) -> bool:
        """Immediately invalidate task cache."""
        task_id = data.get("task_id")
        if task_id:
            return await self.cache_repo.invalidate_task_cache(task_id)
        return True

    async def _handle_write_through(
        self,
        event_type: EventType,
        data: Dict[str, Any],
    ) -> bool:
        """Update cache with new data from event."""
        task_id = data.get("task_id")
        if not task_id:
            return True

        # For task.created events, cache the full task data
        if event_type == EventType.TASK_CREATED:
            try:
                # Extract task data from event payload
                task_data = {
                    "id": task_id,
                    "title": data.get("title"),
                    "description": data.get("description"),
                    "priority": data.get("priority"),
                    "due_date": data.get("due_date"),
                    "status": data.get("status"),
                    "assigned_to": data.get("assigned_to"),
                    "from_event": True,
                }
                return await self.cache_repo.cache_task(task_id, task_data)
            except Exception as e:
                logger.error(f"Failed to write-through cache task {task_id}: {e}")
                return False

        return True

    async def _handle_lazy_invalidation(
        self,
        event_type: EventType,
        data: Dict[str, Any],
    ) -> bool:
        """Mark cache as stale without immediate deletion."""
        # TODO: Implement lazy invalidation with stale-while-revalidate pattern
        # For now, fall back to immediate invalidation
        return await self._handle_immediate_invalidation(event_type, data)

    async def handle_batch_events(self, events: List[Event]) -> Dict[str, bool]:
        """
        Handle cache invalidation for multiple events.

        Args:
            events: List of events to process

        Returns:
            Dictionary mapping event_id to success status
        """
        results = {}
        for event in events:
            try:
                results[event.event_id] = await self.handle_event(event)
            except Exception as e:
                logger.error(f"Failed to handle event {event.event_id}: {e}")
                results[event.event_id] = False

        return results


class CacheRefreshStrategy:
    """
    Strategies for refreshing cache data from source.

    Implements cache expiration and refresh patterns:
    - Periodic refresh: Refresh cache at intervals
    - On-demand refresh: Refresh when accessed and stale
    - Event-triggered refresh: Refresh after event processing
    """

    def __init__(
        self,
        cache_repo: TaskCacheRepository,
        refresh_interval_seconds: int = 300,  # 5 minutes
    ):
        """
        Initialize refresh strategy.

        Args:
            cache_repo: TaskCacheRepository instance
            refresh_interval_seconds: Interval for periodic refresh
        """
        self.cache_repo = cache_repo
        self.refresh_interval_seconds = refresh_interval_seconds
        self.last_refresh: Dict[str, float] = {}

    async def should_refresh(
        self,
        key: str,
        last_refresh_time: Optional[float] = None,
    ) -> bool:
        """
        Determine if cache should be refreshed.

        Args:
            key: Cache key
            last_refresh_time: Optional last refresh timestamp

        Returns:
            True if refresh is needed
        """
        if last_refresh_time is None:
            last_refresh_time = self.last_refresh.get(key, 0)

        import time
        current_time = time.time()
        elapsed = current_time - last_refresh_time

        return elapsed >= self.refresh_interval_seconds

    def mark_refreshed(self, key: str) -> None:
        """Mark key as refreshed at current time."""
        import time
        self.last_refresh[key] = time.time()

    async def refresh_on_demand(
        self,
        task_id: str,
        fetch_fn,  # Callable that fetches fresh data from source
    ) -> Optional[Any]:
        """
        Refresh cache on-demand if stale.

        Args:
            task_id: Task identifier
            fetch_fn: Async function to fetch fresh data

        Returns:
            Fresh data or cached data if still valid
        """
        try:
            # Check cache first
            cached = await self.cache_repo.get_cached_task(task_id)
            if cached and not self.should_refresh(task_id):
                logger.debug(f"Cache valid for task {task_id}, skipping refresh")
                return cached

            # Fetch fresh data
            logger.debug(f"Refreshing cache for task {task_id}")
            fresh_data = await fetch_fn(task_id)

            if fresh_data:
                # Update cache
                await self.cache_repo.cache_task(task_id, fresh_data)
                self.mark_refreshed(task_id)

            return fresh_data

        except Exception as e:
            logger.error(f"Failed to refresh cache for {task_id}: {e}", exc_info=True)
            # Fall back to cached data
            return await self.cache_repo.get_cached_task(task_id)

    async def refresh_bulk(
        self,
        task_ids: List[str],
        fetch_fn,  # Callable that fetches fresh data for multiple tasks
    ) -> Dict[str, Optional[Any]]:
        """
        Refresh multiple cached tasks.

        Args:
            task_ids: List of task identifiers
            fetch_fn: Async function to fetch fresh data

        Returns:
            Dictionary mapping task_id to fresh data
        """
        try:
            # Check which need refresh
            refresh_needed = [
                task_id for task_id in task_ids
                if self.should_refresh(task_id)
            ]

            if not refresh_needed:
                logger.debug(f"All {len(task_ids)} tasks valid in cache")
                return await self.cache_repo.get_bulk_cached_tasks(task_ids)

            # Fetch fresh data
            logger.debug(f"Refreshing {len(refresh_needed)} of {len(task_ids)} tasks")
            fresh_data = await fetch_fn(refresh_needed)

            # Update cache for refreshed items
            if fresh_data:
                await self.cache_repo.bulk_cache_tasks(fresh_data)

                for task_id in refresh_needed:
                    if task_id in fresh_data:
                        self.mark_refreshed(task_id)

            # Combine fresh and cached data
            result = {}
            for task_id in task_ids:
                if task_id in fresh_data:
                    result[task_id] = fresh_data[task_id]
                else:
                    result[task_id] = await self.cache_repo.get_cached_task(task_id)

            return result

        except Exception as e:
            logger.error(f"Failed to bulk refresh cache: {e}", exc_info=True)
            # Fall back to cached data
            return await self.cache_repo.get_bulk_cached_tasks(task_ids)


# Singleton instances
_invalidation_strategy_instance: Optional[CacheInvalidationStrategy] = None
_refresh_strategy_instance: Optional[CacheRefreshStrategy] = None


def get_invalidation_strategy(
    cache_repo: Optional[TaskCacheRepository] = None,
) -> CacheInvalidationStrategy:
    """Get or create CacheInvalidationStrategy singleton."""
    global _invalidation_strategy_instance
    if _invalidation_strategy_instance is None:
        from src.dapr.cache import get_task_cache_repository
        repo = cache_repo or get_task_cache_repository()
        _invalidation_strategy_instance = CacheInvalidationStrategy(repo)
    return _invalidation_strategy_instance


def get_refresh_strategy(
    cache_repo: Optional[TaskCacheRepository] = None,
    refresh_interval_seconds: int = 300,
) -> CacheRefreshStrategy:
    """Get or create CacheRefreshStrategy singleton."""
    global _refresh_strategy_instance
    if _refresh_strategy_instance is None:
        from src.dapr.cache import get_task_cache_repository
        repo = cache_repo or get_task_cache_repository()
        _refresh_strategy_instance = CacheRefreshStrategy(repo, refresh_interval_seconds)
    return _refresh_strategy_instance
