# [T015] Dapr PubSub Client
# Publish and subscribe to events via Dapr Kafka integration

import json
import logging
from typing import Any, Callable, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

import aiohttp
from aiohttp import ClientSession

from src.config import Settings

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """Event types for Phase V services"""
    # Task events
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_COMPLETED = "task.completed"
    TASK_DELETED = "task.deleted"
    TASK_ARCHIVED = "task.archived"

    # Reminder events
    REMINDER_CREATED = "reminder.created"
    REMINDER_SENT = "reminder.sent"
    REMINDER_DISMISSED = "reminder.dismissed"

    # Tag events
    TAG_CREATED = "tag.created"
    TAG_DELETED = "tag.deleted"
    TASK_TAGGED = "task.tagged"
    TASK_UNTAGGED = "task.untagged"

    # System events
    AUDIT_LOG = "audit.log"


class Topic(str, Enum):
    """Kafka topics for Phase V"""
    # Task Service publishes to these topics
    TASK_EVENTS = "task-events"
    TASK_UPDATES = "task-updates"

    # All services subscribe to these topics
    REMINDERS = "reminders"
    AUDIT_EVENTS = "audit-events"


@dataclass
class Event:
    """Base event structure for all Phase V events"""
    event_type: EventType
    source_service: str
    aggregate_id: str  # Task ID, Reminder ID, etc
    user_id: str
    timestamp: datetime
    data: Dict[str, Any]
    metadata: Optional[Dict[str, Any]] = None
    version: str = "1.0"
    trace_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            **asdict(self),
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type.value,
        }

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "Event":
        """Create Event from dictionary"""
        return Event(
            event_type=EventType(data["event_type"]),
            source_service=data["source_service"],
            aggregate_id=data["aggregate_id"],
            user_id=data["user_id"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            data=data["data"],
            metadata=data.get("metadata"),
            version=data.get("version", "1.0"),
            trace_id=data.get("trace_id"),
        )


class DaprPubSubClient:
    """
    Dapr PubSub client for publishing and subscribing to events.

    Uses Dapr's HTTP API for PubSub operations with Kafka backend.
    """

    def __init__(self, settings: Optional[Settings] = None):
        """
        Initialize Dapr PubSub client.

        Args:
            settings: Application settings with Dapr configuration
        """
        self.settings = settings or Settings()
        self.dapr_url = f"http://{self.settings.DAPR_HOST}:{self.settings.DAPR_PORT}"
        self.pubsub_name = "phase-v-pubsub"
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

    async def publish(
        self,
        topic: Topic,
        event: Event,
        content_type: str = "application/json",
    ) -> bool:
        """
        Publish an event to a Kafka topic via Dapr.

        Args:
            topic: Target topic (Kafka topic name)
            event: Event to publish
            content_type: Content type for the event

        Returns:
            True if successful, False otherwise

        Raises:
            aiohttp.ClientError: If HTTP request fails
        """
        try:
            session = await self._get_session()
            url = f"{self.dapr_url}/v1.0/publish/{self.pubsub_name}/{topic.value}"

            headers = {
                "Content-Type": content_type,
                "X-Event-Type": event.event_type.value,
                "X-Trace-ID": event.trace_id or "unknown",
            }

            payload = event.to_json()

            logger.info(
                f"Publishing event: {event.event_type.value} to {topic.value}",
                extra={
                    "event_type": event.event_type.value,
                    "topic": topic.value,
                    "trace_id": event.trace_id,
                }
            )

            async with session.post(url, data=payload, headers=headers) as resp:
                if resp.status == 204:  # No content - success
                    logger.debug(f"Event published successfully: {event.event_type.value}")
                    return True
                else:
                    error_text = await resp.text()
                    logger.error(
                        f"Failed to publish event: {resp.status} - {error_text}",
                        extra={
                            "status": resp.status,
                            "event_type": event.event_type.value,
                        }
                    )
                    return False

        except Exception as e:
            logger.error(
                f"Error publishing event: {str(e)}",
                exc_info=True,
                extra={
                    "event_type": event.event_type.value,
                    "topic": topic.value,
                }
            )
            raise

    async def subscribe(
        self,
        topic: Topic,
        handler: Callable[[Event], Any],
        route_prefix: str = "/dapr/subscribe",
    ) -> Dict[str, Any]:
        """
        Subscribe to a topic via Dapr.

        This returns subscription metadata that should be registered as a route handler.

        Args:
            topic: Topic to subscribe to
            handler: Async callable to handle events
            route_prefix: FastAPI route prefix for Dapr subscriptions

        Returns:
            Subscription configuration for FastAPI route
        """
        return {
            "pubsubName": self.pubsub_name,
            "topic": topic.value,
            "route": f"{route_prefix}/{topic.value}",
            "handler": handler,
        }

    async def publish_task_created(
        self,
        task_id: str,
        user_id: str,
        title: str,
        priority: str,
        trace_id: Optional[str] = None,
    ) -> bool:
        """Publish TASK_CREATED event"""
        event = Event(
            event_type=EventType.TASK_CREATED,
            source_service="task-service",
            aggregate_id=task_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            data={
                "title": title,
                "priority": priority,
            },
            trace_id=trace_id,
        )
        return await self.publish(Topic.TASK_EVENTS, event)

    async def publish_task_updated(
        self,
        task_id: str,
        user_id: str,
        changes: Dict[str, Any],
        trace_id: Optional[str] = None,
    ) -> bool:
        """Publish TASK_UPDATED event"""
        event = Event(
            event_type=EventType.TASK_UPDATED,
            source_service="task-service",
            aggregate_id=task_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            data=changes,
            trace_id=trace_id,
        )
        return await self.publish(Topic.TASK_UPDATES, event)

    async def publish_task_completed(
        self,
        task_id: str,
        user_id: str,
        trace_id: Optional[str] = None,
    ) -> bool:
        """Publish TASK_COMPLETED event"""
        event = Event(
            event_type=EventType.TASK_COMPLETED,
            source_service="task-service",
            aggregate_id=task_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            data={"status": "Complete"},
            trace_id=trace_id,
        )
        return await self.publish(Topic.TASK_EVENTS, event)

    async def publish_reminder_sent(
        self,
        reminder_id: str,
        task_id: str,
        user_id: str,
        trace_id: Optional[str] = None,
    ) -> bool:
        """Publish REMINDER_SENT event"""
        event = Event(
            event_type=EventType.REMINDER_SENT,
            source_service="task-service",
            aggregate_id=reminder_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            data={"task_id": task_id},
            trace_id=trace_id,
        )
        return await self.publish(Topic.REMINDERS, event)

    async def publish_audit_log(
        self,
        event_type: str,
        aggregate_id: str,
        user_id: str,
        data: Dict[str, Any],
        trace_id: Optional[str] = None,
    ) -> bool:
        """Publish audit log event"""
        event = Event(
            event_type=EventType.AUDIT_LOG,
            source_service="task-service",
            aggregate_id=aggregate_id,
            user_id=user_id,
            timestamp=datetime.utcnow(),
            data={**data, "event_type": event_type},
            trace_id=trace_id,
        )
        return await self.publish(Topic.AUDIT_EVENTS, event)


# Singleton instance for use in FastAPI
_pubsub_client: Optional[DaprPubSubClient] = None


def get_pubsub_client(settings: Optional[Settings] = None) -> DaprPubSubClient:
    """Get or create PubSub client"""
    global _pubsub_client
    if _pubsub_client is None:
        _pubsub_client = DaprPubSubClient(settings)
    return _pubsub_client


async def publish_event(
    topic: Topic,
    event: Event,
    settings: Optional[Settings] = None,
) -> bool:
    """
    Convenience function to publish an event.

    Usage:
        await publish_event(
            Topic.TASK_EVENTS,
            Event(event_type=EventType.TASK_CREATED, ...)
        )
    """
    client = get_pubsub_client(settings)
    return await client.publish(topic, event)
