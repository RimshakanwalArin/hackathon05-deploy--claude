"""
[T020-T021] Shared Dapr utilities for Phase V services

Provides reusable patterns for:
- Publishing events to Dapr Pub/Sub (T020)
- Subscribing to events from Dapr Pub/Sub (T021)
"""

from .publisher import (
    DaprPublisher,
    PublisherTopic,
    get_publisher,
    reset_publisher,
)

from .subscriber import (
    EventSubscriber,
    SubscriberTopic,
    SubscriberFactory,
    get_subscriber,
    reset_subscriber,
    subscribe_to_task_events,
    subscribe_to_reminders,
    subscribe_to_audit,
)

__all__ = [
    # Publisher
    "DaprPublisher",
    "PublisherTopic",
    "get_publisher",
    "reset_publisher",
    # Subscriber
    "EventSubscriber",
    "SubscriberTopic",
    "SubscriberFactory",
    "get_subscriber",
    "reset_subscriber",
    "subscribe_to_task_events",
    "subscribe_to_reminders",
    "subscribe_to_audit",
]
