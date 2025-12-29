# [T006] Dapr Client Utilities
# Helper functions for Dapr Pub/Sub and State management

import json
import logging
from typing import Any, Optional

from dapr.clients import DaprClient

logger = logging.getLogger(__name__)


class DaprPubSubClient:
    """Dapr Pub/Sub client for publishing events"""

    def __init__(self, dapr_host: str = "localhost", dapr_grpc_port: int = 50001):
        self.client = DaprClient(f"{dapr_host}:{dapr_grpc_port}")

    async def publish(
        self, pubsub_name: str, topic: str, event: dict, content_type: str = "application/json"
    ) -> None:
        """
        Publish an event to Kafka topic via Dapr.

        Args:
            pubsub_name: Name of Dapr Pub/Sub component (e.g., 'kafka-pubsub')
            topic: Kafka topic name
            event: Event data (will be JSON serialized)
            content_type: MIME type (default: application/json)

        Raises:
            Exception: If publishing fails
        """
        try:
            await self.client.publish_event(
                pubsub_name=pubsub_name,
                topic_name=topic,
                data=json.dumps(event),
                content_type=content_type,
            )
            logger.info(f"Published event to {pubsub_name}/{topic}: {event}")
        except Exception as e:
            logger.error(f"Failed to publish event to {topic}: {e}")
            raise

    def close(self) -> None:
        """Close Dapr client connection"""
        self.client.close()


class DaprStateClient:
    """Dapr State client for managing service state"""

    def __init__(self, dapr_host: str = "localhost", dapr_grpc_port: int = 50001):
        self.client = DaprClient(f"{dapr_host}:{dapr_grpc_port}")

    async def save_state(
        self, state_store: str, key: str, value: Any, etag: Optional[str] = None
    ) -> None:
        """
        Save state to Dapr state store.

        Args:
            state_store: Name of Dapr State component (e.g., 'postgres-state')
            key: State key
            value: State value (will be JSON serialized)
            etag: Optional ETag for optimistic concurrency control
        """
        try:
            await self.client.save_state(
                store_name=state_store, key=key, value=json.dumps(value), etag=etag
            )
            logger.info(f"Saved state to {state_store}: {key}")
        except Exception as e:
            logger.error(f"Failed to save state {key}: {e}")
            raise

    async def get_state(self, state_store: str, key: str) -> Optional[dict]:
        """
        Retrieve state from Dapr state store.

        Args:
            state_store: Name of Dapr State component
            key: State key

        Returns:
            State value or None if not found
        """
        try:
            result = await self.client.get_state(store_name=state_store, key=key)
            if result.data:
                return json.loads(result.data)
            return None
        except Exception as e:
            logger.error(f"Failed to get state {key}: {e}")
            raise

    async def delete_state(self, state_store: str, key: str) -> None:
        """
        Delete state from Dapr state store.

        Args:
            state_store: Name of Dapr State component
            key: State key
        """
        try:
            await self.client.delete_state(store_name=state_store, key=key)
            logger.info(f"Deleted state from {state_store}: {key}")
        except Exception as e:
            logger.error(f"Failed to delete state {key}: {e}")
            raise

    def close(self) -> None:
        """Close Dapr client connection"""
        self.client.close()
