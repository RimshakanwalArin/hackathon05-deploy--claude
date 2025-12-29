"""
Event handling module for Phase V task service

Provides event serialization, validation, and versioning support
using JSON schemas and the Dapr pub/sub abstraction.
"""

from src.events.serializer import (
    EventSerializer,
    EventValidator,
    SchemaVersionManager,
    get_event_serializer,
)

__all__ = [
    "EventSerializer",
    "EventValidator",
    "SchemaVersionManager",
    "get_event_serializer",
]
