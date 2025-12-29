# [T015] Dapr State Store Client
# Manage application state via Dapr PostgreSQL state store

import json
import logging
from typing import Any, Dict, List, Optional

import aiohttp
from aiohttp import ClientSession

from src.config import Settings

logger = logging.getLogger(__name__)


class DaprStateStoreClient:
    """
    Dapr State Store client for managing application state.

    Uses Dapr's HTTP API with PostgreSQL state store backend.
    Provides distributed state management for caching and cross-service coordination.
    """

    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize State Store client.

        Args:
            settings: Application settings with Dapr configuration
        """
        self.settings = settings or Settings()
        self.dapr_url = f"http://{self.settings.DAPR_HOST}:{self.settings.DAPR_PORT}"
        self.state_store_name = "phase-v-state"
        self.session: Optional[ClientSession] = None

    async def __aenter__(self):
        """Async context manager entry"""
        self.session = ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()

    async def _get_session(self) -> ClientSession:
        """Get or create aiohttp session"""
        if not self.session:
            self.session = ClientSession()
        return self.session

    async def save_state(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """
        Save state to store.

        Args:
            key: State key
            value: State value (any JSON-serializable object)
            ttl_seconds: Optional time-to-live in seconds
            metadata: Optional Dapr metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}"

            state_item = {
                "key": key,
                "value": value,
            }

            if ttl_seconds:
                state_item["metadata"] = {
                    "ttlInSeconds": str(ttl_seconds),
                    **(metadata or {}),
                }
            elif metadata:
                state_item["metadata"] = metadata

            logger.debug(f"Saving state: {key}", extra={"key": key})

            async with session.post(
                url,
                json=[state_item],
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 204:  # No content - success
                    logger.debug(f"State saved successfully: {key}")
                    return True
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to save state: {resp.status} - {error_text}",
                        extra={"status": resp.status, "key": key}
                    )
                    return False

        except Exception as e:
            logger.error(
                f"Error saving state: {str(e)}",
                exc_info=True,
                extra={"key": key}
            )
            raise

    async def get_state(
        self,
        key: str,
        metadata: Optional[Dict[str, str]] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve state from store.

        Args:
            key: State key
            metadata: Optional Dapr metadata

        Returns:
            State value or None if not found
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}/{key}"

            logger.debug(f"Retrieving state: {key}", extra={"key": key})

            async with session.get(
                url,
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    logger.debug(f"State retrieved: {key}")
                    return data
                elif resp.status == 404:
                    logger.debug(f"State not found: {key}")
                    return None
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to retrieve state: {resp.status} - {error_text}",
                        extra={"status": resp.status, "key": key}
                    )
                    return None

        except Exception as e:
            logger.error(
                f"Error retrieving state: {str(e)}",
                exc_info=True,
                extra={"key": key}
            )
            raise

    async def delete_state(
        self,
        key: str,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """
        Delete state from store.

        Args:
            key: State key
            metadata: Optional Dapr metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}/{key}"

            logger.debug(f"Deleting state: {key}", extra={"key": key})

            async with session.delete(
                url,
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 204:  # No content - success
                    logger.debug(f"State deleted successfully: {key}")
                    return True
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to delete state: {resp.status} - {error_text}",
                        extra={"status": resp.status, "key": key}
                    )
                    return False

        except Exception as e:
            logger.error(
                f"Error deleting state: {str(e)}",
                exc_info=True,
                extra={"key": key}
            )
            raise

    async def bulk_save_state(
        self,
        states: List[tuple],  # List of (key, value) tuples
        ttl_seconds: Optional[int] = None,
    ) -> bool:
        """
        Save multiple state items in bulk.

        Args:
            states: List of (key, value) tuples
            ttl_seconds: Optional time-to-live in seconds for all items

        Returns:
            True if successful, False otherwise
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}"

            state_items = []
            for key, value in states:
                item = {"key": key, "value": value}
                if ttl_seconds:
                    item["metadata"] = {"ttlInSeconds": str(ttl_seconds)}
                state_items.append(item)

            logger.debug(f"Bulk saving {len(states)} state items")

            async with session.post(
                url,
                json=state_items,
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 204:
                    logger.debug(f"Bulk save successful: {len(states)} items")
                    return True
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to bulk save: {resp.status} - {error_text}",
                        extra={"status": resp.status, "count": len(states)}
                    )
                    return False

        except Exception as e:
            logger.error(
                f"Error bulk saving state: {str(e)}",
                exc_info=True,
                extra={"count": len(states)}
            )
            raise

    async def get_bulk_state(
        self,
        keys: List[str],
    ) -> Dict[str, Optional[Any]]:
        """
        Retrieve multiple state items.

        Args:
            keys: List of state keys

        Returns:
            Dictionary mapping keys to values (None if not found)
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}/bulk"

            logger.debug(f"Bulk retrieving {len(keys)} state items")

            async with session.post(
                url,
                json={"keys": keys},
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    logger.debug(f"Bulk retrieve successful: {len(data)} items")
                    return {item["key"]: item["value"] for item in data}
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to bulk retrieve: {resp.status} - {error_text}",
                        extra={"status": resp.status, "count": len(keys)}
                    )
                    return {}

        except Exception as e:
            logger.error(
                f"Error bulk retrieving state: {str(e)}",
                exc_info=True,
                extra={"count": len(keys)}
            )
            raise

    async def transaction(
        self,
        operations: List[Dict[str, Any]],
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """
        Execute transactional state operations.

        Args:
            operations: List of operation dicts with keys:
                - "operation": "upsert" | "delete"
                - "request": {"key": "...", "value": "..."}
            metadata: Optional Dapr metadata

        Returns:
            True if successful, False otherwise
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/state/{self.state_store_name}/transaction"

            logger.debug(f"Executing {len(operations)} state operations")

            async with session.post(
                url,
                json={"operations": operations},
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status == 204:
                    logger.debug(f"Transaction successful: {len(operations)} ops")
                    return True
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed transaction: {resp.status} - {error_text}",
                        extra={"status": resp.status, "count": len(operations)}
                    )
                    return False

        except Exception as e:
            logger.error(
                f"Error executing transaction: {str(e)}",
                exc_info=True,
                extra={"count": len(operations)}
            )
            raise


# Singleton instance for use in FastAPI
_state_client: Optional[DaprStateStoreClient] = None


def get_state_client(settings: Optional[Settings] = None) -> DaprStateStoreClient:
    """Get or create State Store client"""
    global _state_client
    if _state_client is None:
        _state_client = DaprStateStoreClient(settings)
    return _state_client


# Common state key patterns
class StateKeys:
    """Common state key patterns for Phase V"""

    @staticmethod
    def task_cache_key(task_id: str) -> str:
        """Cache key for task"""
        return f"task:{task_id}"

    @staticmethod
    def user_tasks_key(user_id: str) -> str:
        """Cache key for user's tasks"""
        return f"user_tasks:{user_id}"

    @staticmethod
    def reminder_queue_key() -> str:
        """Cache key for reminder queue"""
        return "reminder_queue"

    @staticmethod
    def service_status_key(service_name: str) -> str:
        """Cache key for service status"""
        return f"service_status:{service_name}"
