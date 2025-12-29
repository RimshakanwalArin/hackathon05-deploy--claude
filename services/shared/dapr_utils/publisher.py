#!/usr/bin/env python3
# [T020] Dapr Pub/Sub Publisher Helper
# Shared publisher utility for all Phase V services

import logging
from typing import Any, Dict, Optional
from enum import Enum
from uuid import uuid4
from datetime import datetime

logger = logging.getLogger(__name__)


class PublisherTopic(Enum):
    """Dapr Pub/Sub topics for Phase V services"""
    TASK_EVENTS = "task-events"
    TASK_UPDATES = "task-updates"
    REMINDERS = "reminders"
    AUDIT_EVENTS = "audit-events"


class DaprPublisher:
    """
    Shared Dapr Pub/Sub publisher for Phase V services.

    Provides simplified event publishing interface with automatic:
    - Event ID generation (UUID v4)
    - Timestamp creation (ISO 8601)
    - Dapr configuration
    - Error handling and logging
    - Message serialization

    Usage:
        publisher = DaprPublisher(
            pubsub_client=dapr_client,
            service_name="task-service"
        )

        await publisher.publish_task_created(
            task_id="task-123",
            title="New task",
            priority="high",
            user_id="user456"
        )
    """

    def __init__(
        self,
        pubsub_client,  # DaprPubSubClient instance
        service_name: str,
        correlation_id: Optional[str] = None,
    ):
        """
        Initialize Dapr publisher.

        Args:
            pubsub_client: Configured DaprPubSubClient instance
            service_name: Name of the service (task-service, notification-service, etc.)
            correlation_id: Optional correlation ID for distributed tracing
        """
        self.pubsub_client = pubsub_client
        self.service_name = service_name
        self.correlation_id = correlation_id or str(uuid4())

    async def publish_event(
        self,
        topic: PublisherTopic,
        event_type: str,
        data: Dict[str, Any],
        causation_id: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
        version: str = "1.0",
    ) -> bool:
        """
        Publish event to Dapr Pub/Sub topic.

        Args:
            topic: Dapr topic to publish to
            event_type: Event type (e.g., "task.created")
            data: Event payload data
            causation_id: Optional ID of event that caused this event
            metadata: Optional metadata (ip_address, user_agent, request_id)
            version: Schema version (default "1.0")

        Returns:
            True if published successfully, False otherwise
        """
        try:
            from src.dapr.pubsub import Event, EventType, Topic

            # Determine aggregate_id and aggregate_type from data
            aggregate_id = (
                data.get("task_id")
                or data.get("reminder_id")
                or data.get("tag_id")
                or data.get("resource_id")
                or str(uuid4())
            )

            aggregate_type = self._determine_aggregate_type(event_type)
            user_id = data.get("user_id", "system")

            # Create event
            event = Event(
                event_type=EventType(event_type),
                aggregate_id=aggregate_id,
                aggregate_type=aggregate_type,
                user_id=user_id,
                data=data,
                correlation_id=self.correlation_id,
                causation_id=causation_id,
                version=version,
                source_service=self.service_name,
            )

            # Add metadata
            if metadata:
                event.metadata = metadata

            # Determine Dapr topic
            dapr_topic = self._map_to_dapr_topic(topic)

            # Publish via Dapr
            logger.debug(
                f"Publishing event {event_type} to {dapr_topic}",
                extra={
                    "event_id": event.event_id,
                    "event_type": event_type,
                    "topic": dapr_topic,
                    "service": self.service_name,
                }
            )

            success = await self.pubsub_client.publish(dapr_topic, event)

            if success:
                logger.info(
                    f"Event published: {event_type}",
                    extra={
                        "event_id": event.event_id,
                        "topic": dapr_topic,
                    }
                )
            else:
                logger.error(f"Failed to publish event: {event_type}")

            return success

        except Exception as e:
            logger.error(
                f"Error publishing event {event_type}: {str(e)}",
                exc_info=True,
                extra={"service": self.service_name, "topic": topic.value}
            )
            return False

    async def publish_task_created(
        self,
        task_id: str,
        title: str,
        user_id: str,
        priority: str = "medium",
        description: Optional[str] = None,
        due_date: Optional[str] = None,
        assigned_to: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish task.created event."""
        data = {
            "task_id": task_id,
            "title": title,
            "priority": priority,
            "user_id": user_id,
        }
        if description:
            data["description"] = description
        if due_date:
            data["due_date"] = due_date
        if assigned_to:
            data["assigned_to"] = assigned_to

        return await self.publish_event(
            topic=PublisherTopic.TASK_EVENTS,
            event_type="task.created",
            data=data,
            metadata=metadata,
        )

    async def publish_task_updated(
        self,
        task_id: str,
        updated_fields: Dict[str, Any],
        user_id: str,
        previous_values: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish task.updated event."""
        data = {
            "task_id": task_id,
            "updated_fields": updated_fields,
            "user_id": user_id,
        }
        if previous_values:
            data["previous_values"] = previous_values

        return await self.publish_event(
            topic=PublisherTopic.TASK_UPDATES,
            event_type="task.updated",
            data=data,
            metadata=metadata,
        )

    async def publish_task_completed(
        self,
        task_id: str,
        user_id: str,
        completion_notes: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish task.completed event."""
        data = {
            "task_id": task_id,
            "completed_at": datetime.utcnow().isoformat() + "Z",
            "user_id": user_id,
        }
        if completion_notes:
            data["completion_notes"] = completion_notes

        return await self.publish_event(
            topic=PublisherTopic.TASK_EVENTS,
            event_type="task.completed",
            data=data,
            metadata=metadata,
        )

    async def publish_task_deleted(
        self,
        task_id: str,
        user_id: str,
        reason: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish task.deleted event."""
        data = {
            "task_id": task_id,
            "deleted_at": datetime.utcnow().isoformat() + "Z",
            "user_id": user_id,
        }
        if reason:
            data["reason"] = reason

        return await self.publish_event(
            topic=PublisherTopic.TASK_EVENTS,
            event_type="task.deleted",
            data=data,
            metadata=metadata,
        )

    async def publish_reminder_sent(
        self,
        reminder_id: str,
        task_id: str,
        user_id: str,
        channel: str,
        recipient: str,
        delivery_status: str = "sent",
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish reminder.sent event."""
        data = {
            "reminder_id": reminder_id,
            "task_id": task_id,
            "user_id": user_id,
            "channel": channel,
            "recipient": recipient,
            "sent_at": datetime.utcnow().isoformat() + "Z",
            "delivery_status": delivery_status,
        }

        return await self.publish_event(
            topic=PublisherTopic.REMINDERS,
            event_type="reminder.sent",
            data=data,
            metadata=metadata,
        )

    async def publish_audit_log(
        self,
        action: str,
        resource_type: str,
        resource_id: str,
        user_id: str,
        status: str = "success",
        details: Optional[Dict[str, Any]] = None,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None,
    ) -> bool:
        """Publish audit.log event for compliance."""
        data = {
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "user_id": user_id,
            "status": status,
        }
        if details:
            data["details"] = details
        if error_message:
            data["error_message"] = error_message

        return await self.publish_event(
            topic=PublisherTopic.AUDIT_EVENTS,
            event_type="audit.log",
            data=data,
            metadata=metadata,
        )

    def set_correlation_id(self, correlation_id: str) -> None:
        """Set correlation ID for distributed tracing."""
        self.correlation_id = correlation_id
        logger.debug(f"Correlation ID set: {correlation_id}")

    @staticmethod
    def _determine_aggregate_type(event_type: str) -> str:
        """Determine aggregate type from event type."""
        if event_type.startswith("task."):
            return "task"
        elif event_type.startswith("reminder."):
            return "reminder"
        elif event_type.startswith("tag."):
            return "tag"
        elif event_type.startswith("audit."):
            return "audit"
        else:
            return "unknown"

    @staticmethod
    def _map_to_dapr_topic(topic: PublisherTopic) -> str:
        """Map internal topic enum to Dapr topic name."""
        return topic.value


# Singleton publisher instance (per service)
_publisher_instance = None


def get_publisher(
    pubsub_client,
    service_name: str,
    correlation_id: Optional[str] = None,
) -> DaprPublisher:
    """Get or create publisher singleton."""
    global _publisher_instance
    if _publisher_instance is None:
        _publisher_instance = DaprPublisher(pubsub_client, service_name, correlation_id)
    return _publisher_instance


def reset_publisher() -> None:
    """Reset publisher singleton (useful for testing)."""
    global _publisher_instance
    _publisher_instance = None
