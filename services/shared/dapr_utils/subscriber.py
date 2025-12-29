#!/usr/bin/env python3
# [T021] Dapr Pub/Sub Subscriber Pattern
# Shared subscriber patterns for Phase V services

import logging
import json
from typing import Callable, Dict, Optional, List
from functools import wraps
from enum import Enum

logger = logging.getLogger(__name__)


class SubscriberTopic(Enum):
    """Dapr Pub/Sub topics for subscription"""
    TASK_EVENTS = "task-events"
    TASK_UPDATES = "task-updates"
    REMINDERS = "reminders"
    AUDIT_EVENTS = "audit-events"


class EventSubscriber:
    """
    Dapr Pub/Sub event subscriber registry and handler.

    Manages event subscriptions and routes events to registered handlers.
    Supports:
    - Multiple handlers per event type
    - Automatic event deserialization
    - Error handling and logging
    - Dead-letter queue support
    - Metrics collection

    Usage:
        subscriber = EventSubscriber()

        @subscriber.on("task.created")
        async def handle_task_created(event):
            print(f"Task created: {event.aggregate_id}")

        @subscriber.on("task.updated", topic="task-updates")
        async def handle_task_updated(event):
            print(f"Task updated: {event.aggregate_id}")

        # Setup Dapr subscription routes
        app.include_router(subscriber.get_router())
    """

    def __init__(self, service_name: str):
        """
        Initialize subscriber.

        Args:
            service_name: Name of the service (used for routing and logging)
        """
        self.service_name = service_name
        self.handlers: Dict[str, List[Callable]] = {}
        self.topic_subscriptions: Dict[str, str] = {}
        self.metrics = {
            "events_received": 0,
            "events_processed": 0,
            "events_failed": 0,
        }

    def on(
        self,
        event_type: str,
        topic: Optional[str] = None,
    ):
        """
        Decorator to register event handler.

        Args:
            event_type: Event type to handle (e.g., "task.created")
            topic: Optional Dapr topic (defaults to inferred topic)

        Usage:
            @subscriber.on("task.created")
            async def handle_task_created(event):
                ...
        """
        def decorator(handler: Callable):
            if event_type not in self.handlers:
                self.handlers[event_type] = []

            self.handlers[event_type].append(handler)

            # Map topic if provided
            if topic:
                self.topic_subscriptions[event_type] = topic

            logger.info(
                f"Registered handler for {event_type}",
                extra={"service": self.service_name, "topic": topic or "auto"}
            )

            @wraps(handler)
            async def wrapper(*args, **kwargs):
                return await handler(*args, **kwargs)

            return wrapper

        return decorator

    async def handle_event(self, event_dict: Dict) -> dict:
        """
        Handle incoming event from Dapr subscription.

        Args:
            event_dict: Event dictionary from Dapr

        Returns:
            Response dict for Dapr ({"status": "ok"} or {"status": "fail"})
        """
        try:
            self.metrics["events_received"] += 1

            # Deserialize event
            from src.events import get_event_serializer

            serializer = get_event_serializer()
            event_type = event_dict.get("event_type")

            logger.debug(
                f"Handling event: {event_type}",
                extra={"event_id": event_dict.get("event_id")}
            )

            # Deserialize and validate
            try:
                event = serializer.deserialize(json.dumps(event_dict))
            except ValueError as e:
                logger.error(
                    f"Failed to deserialize event {event_type}: {e}",
                    extra={"event_id": event_dict.get("event_id")}
                )
                return {"status": "fail", "error": "Invalid event format"}

            # Route to handlers
            handlers = self.handlers.get(event_type, [])

            if not handlers:
                logger.warning(
                    f"No handlers registered for {event_type}",
                    extra={"event_id": event_dict.get("event_id")}
                )
                # Still return success to acknowledge receipt
                return {"status": "ok"}

            # Execute all handlers
            errors = []
            for handler in handlers:
                try:
                    logger.debug(
                        f"Executing handler: {handler.__name__}",
                        extra={"event_type": event_type}
                    )
                    await handler(event)

                except Exception as e:
                    error_msg = f"Handler {handler.__name__} failed: {str(e)}"
                    logger.error(
                        error_msg,
                        exc_info=True,
                        extra={
                            "event_type": event_type,
                            "event_id": event_dict.get("event_id"),
                            "handler": handler.__name__,
                        }
                    )
                    errors.append(error_msg)

            # Check for errors
            if errors:
                self.metrics["events_failed"] += 1
                # Return fail to trigger retry
                return {"status": "fail", "errors": errors}

            self.metrics["events_processed"] += 1
            logger.info(
                f"Event processed: {event_type}",
                extra={"event_id": event_dict.get("event_id")}
            )
            return {"status": "ok"}

        except Exception as e:
            logger.error(
                f"Unexpected error handling event: {e}",
                exc_info=True,
            )
            self.metrics["events_failed"] += 1
            return {"status": "fail", "error": str(e)}

    def get_subscriptions(self) -> List[Dict]:
        """
        Get subscription metadata for Dapr configuration.

        Returns:
            List of subscription configurations
        """
        subscriptions = []

        for event_type, handlers in self.handlers.items():
            # Infer topic from event type if not explicitly mapped
            topic = self.topic_subscriptions.get(event_type)

            if not topic:
                topic = self._infer_topic(event_type)

            subscriptions.append({
                "pubsub": "phase-v-pubsub",
                "topic": topic,
                "route": f"/events/{event_type}",
                "event_type": event_type,
            })

        return subscriptions

    def get_router(self):
        """
        Get FastAPI router with subscription endpoints.

        Returns:
            FastAPI APIRouter with subscription routes
        """
        from fastapi import APIRouter, Request

        router = APIRouter()

        @router.post("/dapr/subscribe")
        async def subscribe():
            """Return subscription list for Dapr pub/sub discovery."""
            return self.get_subscriptions()

        @router.post("/events/{event_type}")
        async def handle_event_route(event_type: str, request: Request):
            """Generic event handler route."""
            body = await request.json()
            return await self.handle_event(body)

        return router

    def get_metrics(self) -> Dict:
        """Get subscriber metrics."""
        total = self.metrics["events_received"]
        processed = self.metrics["events_processed"]
        failed = self.metrics["events_failed"]

        success_rate = (processed / total * 100) if total > 0 else 0

        return {
            "events_received": total,
            "events_processed": processed,
            "events_failed": failed,
            "success_rate_percent": round(success_rate, 2),
            "handlers_registered": len(self.handlers),
            "event_types": list(self.handlers.keys()),
        }

    @staticmethod
    def _infer_topic(event_type: str) -> str:
        """Infer Dapr topic from event type."""
        if event_type.startswith("task."):
            return "task-events" if event_type == "task.created" else "task-updates"
        elif event_type.startswith("reminder."):
            return "reminders"
        elif event_type.startswith("audit."):
            return "audit-events"
        else:
            # Default to task-events
            return "task-events"


class SubscriberFactory:
    """
    Factory for creating pre-configured subscribers for each service.

    Usage:
        subscriber = SubscriberFactory.create_task_service_subscriber()
        subscriber = SubscriberFactory.create_notification_service_subscriber()
    """

    @staticmethod
    def create_task_service_subscriber() -> EventSubscriber:
        """Create subscriber for task-service."""
        return EventSubscriber("task-service")

    @staticmethod
    def create_notification_service_subscriber() -> EventSubscriber:
        """Create subscriber for notification-service."""
        subscriber = EventSubscriber("notification-service")
        return subscriber

    @staticmethod
    def create_audit_service_subscriber() -> EventSubscriber:
        """Create subscriber for audit-service."""
        subscriber = EventSubscriber("audit-service")
        return subscriber


# Global subscriber instance per service
_subscriber_instance: Optional[EventSubscriber] = None


def get_subscriber(service_name: str) -> EventSubscriber:
    """Get or create subscriber singleton."""
    global _subscriber_instance
    if _subscriber_instance is None:
        _subscriber_instance = EventSubscriber(service_name)
    return _subscriber_instance


def reset_subscriber() -> None:
    """Reset subscriber singleton (useful for testing)."""
    global _subscriber_instance
    _subscriber_instance = None


# Helper decorators for common subscriptions

def subscribe_to_task_events(event_types: List[str]):
    """
    Decorator for subscribing to task events.

    Usage:
        @subscribe_to_task_events(["task.created", "task.updated"])
        async def handle_task_event(event):
            ...
    """
    def decorator(handler):
        subscriber = get_subscriber("default")
        for event_type in event_types:
            subscriber.on(event_type)(handler)
        return handler
    return decorator


def subscribe_to_reminders(event_types: List[str]):
    """Decorator for subscribing to reminder events."""
    def decorator(handler):
        subscriber = get_subscriber("default")
        for event_type in event_types:
            subscriber.on(event_type, topic="reminders")(handler)
        return handler
    return decorator


def subscribe_to_audit(event_types: List[str]):
    """Decorator for subscribing to audit events."""
    def decorator(handler):
        subscriber = get_subscriber("default")
        for event_type in event_types:
            subscriber.on(event_type, topic="audit-events")(handler)
        return handler
    return decorator
