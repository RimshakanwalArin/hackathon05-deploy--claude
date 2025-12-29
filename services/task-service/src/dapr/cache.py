#!/usr/bin/env python3
# [T018] Dapr State Management Integration - Caching Layer
# High-level caching abstractions for task data with TTL and invalidation

import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, asdict

from src.dapr.statestore import DaprStateStoreClient, StateKeys

logger = logging.getLogger(__name__)


@dataclass
class CachedItem:
    """Represents a cached item with metadata"""
    value: Any
    cached_at: str  # ISO 8601 timestamp
    ttl_seconds: int
    expires_at: str  # ISO 8601 timestamp


class TaskCacheRepository:
    """
    High-level task caching interface using Dapr state store.

    Provides task-specific caching with:
    - 1-hour default TTL for task data
    - Automatic expiration tracking
    - Bulk operations for efficiency
    - Cache hit/miss metrics
    """

    DEFAULT_TTL_SECONDS = 3600  # 1 hour
    LONG_TTL_SECONDS = 86400    # 24 hours

    def __init__(self, state_client: DaprStateStoreClient):
        """
        Initialize task cache repository.

        Args:
            state_client: DaprStateStoreClient instance for state operations
        """
        self.state_client = state_client
        self.cache_hits = 0
        self.cache_misses = 0

    async def cache_task(
        self,
        task_id: str,
        task_data: Dict[str, Any],
        ttl_seconds: Optional[int] = None,
    ) -> bool:
        """
        Cache a task with metadata.

        Args:
            task_id: Task identifier
            task_data: Task data to cache
            ttl_seconds: Optional TTL (default: 1 hour)

        Returns:
            True if caching successful
        """
        try:
            ttl = ttl_seconds or self.DEFAULT_TTL_SECONDS
            cached_item = self._create_cached_item(task_data, ttl)

            key = StateKeys.task_cache_key(task_id)
            success = await self.state_client.save_state(
                key,
                asdict(cached_item),
                ttl_seconds=ttl
            )

            if success:
                logger.debug(f"Cached task: {task_id} (TTL: {ttl}s)")

            return success
        except Exception as e:
            logger.error(f"Failed to cache task {task_id}: {e}", exc_info=True)
            return False

    async def get_cached_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a cached task.

        Args:
            task_id: Task identifier

        Returns:
            Task data if found and not expired, None otherwise
        """
        try:
            key = StateKeys.task_cache_key(task_id)
            cached_data = await self.state_client.get_state(key)

            if cached_data is None:
                self.cache_misses += 1
                logger.debug(f"Cache miss for task: {task_id}")
                return None

            # Check expiration
            if self._is_expired(cached_data):
                logger.debug(f"Cached task expired: {task_id}")
                self.cache_misses += 1
                await self.state_client.delete_state(key)
                return None

            self.cache_hits += 1
            logger.debug(f"Cache hit for task: {task_id}")
            return cached_data.get("value")

        except Exception as e:
            logger.error(f"Failed to retrieve cached task {task_id}: {e}", exc_info=True)
            self.cache_misses += 1
            return None

    async def cache_user_tasks(
        self,
        user_id: str,
        task_ids: List[str],
        ttl_seconds: Optional[int] = None,
    ) -> bool:
        """
        Cache list of user's task IDs.

        Args:
            user_id: User identifier
            task_ids: List of task IDs
            ttl_seconds: Optional TTL (default: 24 hours)

        Returns:
            True if caching successful
        """
        try:
            ttl = ttl_seconds or self.LONG_TTL_SECONDS
            cached_item = self._create_cached_item(task_ids, ttl)

            key = StateKeys.user_tasks_key(user_id)
            success = await self.state_client.save_state(
                key,
                asdict(cached_item),
                ttl_seconds=ttl
            )

            if success:
                logger.debug(f"Cached {len(task_ids)} tasks for user: {user_id}")

            return success
        except Exception as e:
            logger.error(f"Failed to cache user tasks: {e}", exc_info=True)
            return False

    async def get_cached_user_tasks(self, user_id: str) -> Optional[List[str]]:
        """
        Retrieve cached task IDs for user.

        Args:
            user_id: User identifier

        Returns:
            List of task IDs if found, None otherwise
        """
        try:
            key = StateKeys.user_tasks_key(user_id)
            cached_data = await self.state_client.get_state(key)

            if cached_data is None:
                self.cache_misses += 1
                return None

            if self._is_expired(cached_data):
                self.cache_misses += 1
                await self.state_client.delete_state(key)
                return None

            self.cache_hits += 1
            return cached_data.get("value", [])

        except Exception as e:
            logger.error(f"Failed to retrieve cached user tasks: {e}", exc_info=True)
            self.cache_misses += 1
            return None

    async def invalidate_task_cache(self, task_id: str) -> bool:
        """
        Invalidate cache for a specific task.

        Args:
            task_id: Task identifier

        Returns:
            True if invalidation successful
        """
        try:
            key = StateKeys.task_cache_key(task_id)
            success = await self.state_client.delete_state(key)

            if success:
                logger.debug(f"Invalidated cache for task: {task_id}")

            return success
        except Exception as e:
            logger.error(f"Failed to invalidate task cache {task_id}: {e}", exc_info=True)
            return False

    async def invalidate_user_cache(self, user_id: str) -> bool:
        """
        Invalidate cache for a user's task list.

        Args:
            user_id: User identifier

        Returns:
            True if invalidation successful
        """
        try:
            key = StateKeys.user_tasks_key(user_id)
            success = await self.state_client.delete_state(key)

            if success:
                logger.debug(f"Invalidated cache for user: {user_id}")

            return success
        except Exception as e:
            logger.error(f"Failed to invalidate user cache: {e}", exc_info=True)
            return False

    async def bulk_cache_tasks(
        self,
        tasks: Dict[str, Dict[str, Any]],
        ttl_seconds: Optional[int] = None,
    ) -> bool:
        """
        Cache multiple tasks in bulk.

        Args:
            tasks: Dictionary mapping task_id to task_data
            ttl_seconds: Optional TTL for all items

        Returns:
            True if bulk cache successful
        """
        try:
            ttl = ttl_seconds or self.DEFAULT_TTL_SECONDS

            states = []
            for task_id, task_data in tasks.items():
                cached_item = self._create_cached_item(task_data, ttl)
                key = StateKeys.task_cache_key(task_id)
                states.append((key, asdict(cached_item)))

            success = await self.state_client.bulk_save_state(states, ttl_seconds=ttl)

            if success:
                logger.debug(f"Bulk cached {len(tasks)} tasks")

            return success
        except Exception as e:
            logger.error(f"Failed to bulk cache tasks: {e}", exc_info=True)
            return False

    async def get_bulk_cached_tasks(
        self,
        task_ids: List[str],
    ) -> Dict[str, Optional[Dict[str, Any]]]:
        """
        Retrieve multiple cached tasks.

        Args:
            task_ids: List of task IDs

        Returns:
            Dictionary mapping task_id to task_data (None if not found)
        """
        try:
            keys = [StateKeys.task_cache_key(task_id) for task_id in task_ids]
            cached_data_map = await self.state_client.get_bulk_state(keys)

            result = {}
            for task_id, key in zip(task_ids, keys):
                cached_data = cached_data_map.get(key)

                if cached_data is None:
                    result[task_id] = None
                    self.cache_misses += 1
                elif self._is_expired(cached_data):
                    result[task_id] = None
                    self.cache_misses += 1
                    # Async delete in background, don't block
                else:
                    result[task_id] = cached_data.get("value")
                    self.cache_hits += 1

            return result
        except Exception as e:
            logger.error(f"Failed to bulk retrieve cached tasks: {e}", exc_info=True)
            return {task_id: None for task_id in task_ids}

    async def clear_cache(self, task_id: str) -> bool:
        """
        Clear cache for a specific task and related caches.

        Args:
            task_id: Task identifier

        Returns:
            True if successful
        """
        try:
            key = StateKeys.task_cache_key(task_id)
            success = await self.state_client.delete_state(key)
            return success
        except Exception as e:
            logger.error(f"Failed to clear cache for {task_id}: {e}", exc_info=True)
            return False

    def get_metrics(self) -> Dict[str, Any]:
        """
        Get cache metrics.

        Returns:
            Dictionary with cache_hits, cache_misses, and hit_rate
        """
        total = self.cache_hits + self.cache_misses
        hit_rate = (self.cache_hits / total * 100) if total > 0 else 0

        return {
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "total_requests": total,
            "hit_rate_percent": round(hit_rate, 2),
        }

    @staticmethod
    def _create_cached_item(value: Any, ttl_seconds: int) -> CachedItem:
        """Create a cached item with metadata."""
        now = datetime.utcnow()
        expires_at = now + timedelta(seconds=ttl_seconds)

        return CachedItem(
            value=value,
            cached_at=now.isoformat() + "Z",
            ttl_seconds=ttl_seconds,
            expires_at=expires_at.isoformat() + "Z",
        )

    @staticmethod
    def _is_expired(cached_data: Dict[str, Any]) -> bool:
        """Check if cached item is expired."""
        try:
            expires_at_str = cached_data.get("expires_at")
            if not expires_at_str:
                return False

            expires_at = datetime.fromisoformat(expires_at_str.rstrip("Z"))
            return datetime.utcnow() > expires_at
        except Exception:
            return True  # Consider invalid data as expired


# Singleton instance
_cache_repo_instance: Optional[TaskCacheRepository] = None


def get_task_cache_repository(
    state_client: Optional[DaprStateStoreClient] = None,
) -> TaskCacheRepository:
    """Get or create TaskCacheRepository singleton."""
    global _cache_repo_instance
    if _cache_repo_instance is None:
        from src.dapr.statestore import get_state_client
        client = state_client or get_state_client()
        _cache_repo_instance = TaskCacheRepository(client)
    return _cache_repo_instance
