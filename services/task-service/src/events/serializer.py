#!/usr/bin/env python3
# [T017] Event Serialization and Validation
# Handles JSON schema validation, versioning, and serialization of Phase V events

import json
import logging
from typing import Any, Dict, Optional, Type, Union
from datetime import datetime
from pathlib import Path
import jsonschema
from jsonschema import ValidationError, Draft7Validator

from src.dapr.pubsub import Event, EventType, Topic

logger = logging.getLogger(__name__)

# Get the schemas directory path
SCHEMAS_DIR = Path(__file__).parent.parent.parent.parent / "schemas" / "events"


class SchemaVersionManager:
    """Manages event schema versioning and evolution"""

    def __init__(self):
        self.schema_versions = {
            # Version mapping: (event_type, version) -> schema_version
            # Format: "X.Y.Z" where X=major, Y=minor, Z=patch
            # Major: breaking changes
            # Minor: backward-compatible additions
            # Patch: non-breaking fixes
        }
        self.schema_registry = {}
        self._load_schemas()

    def _load_schemas(self) -> None:
        """Load all event schemas from disk"""
        if not SCHEMAS_DIR.exists():
            logger.warning(f"Schemas directory not found: {SCHEMAS_DIR}")
            return

        # Load envelope schema
        envelope_path = SCHEMAS_DIR / "event-envelope.schema.json"
        if envelope_path.exists():
            with open(envelope_path) as f:
                self.schema_registry["event-envelope"] = json.load(f)

        # Load event-specific schemas
        event_schemas = [
            "task-created", "task-updated", "task-completed", "task-archived", "task-deleted",
            "reminder-created", "reminder-sent", "reminder-dismissed",
            "tag-created", "tag-deleted", "task-tagged", "task-untagged",
            "audit-log"
        ]

        for schema_name in event_schemas:
            schema_path = SCHEMAS_DIR / f"{schema_name}.schema.json"
            if schema_path.exists():
                with open(schema_path) as f:
                    self.schema_registry[schema_name] = json.load(f)
            else:
                logger.warning(f"Schema not found: {schema_path}")

    def get_schema(self, event_type: EventType) -> Optional[Dict[str, Any]]:
        """Get schema for an event type"""
        schema_key = event_type.value.replace(".", "-")
        return self.schema_registry.get(schema_key)

    def is_compatible(self, old_version: str, new_version: str) -> bool:
        """Check if new version is backward compatible with old version"""
        try:
            old_parts = [int(x) for x in old_version.split(".")]
            new_parts = [int(x) for x in new_version.split(".")]

            # Pad with zeros
            while len(old_parts) < 3:
                old_parts.append(0)
            while len(new_parts) < 3:
                new_parts.append(0)

            # Major version must match
            if old_parts[0] != new_parts[0]:
                return False

            # Minor version must be >=
            if new_parts[1] < old_parts[1]:
                return False

            return True
        except (ValueError, IndexError):
            return False


class EventValidator:
    """Validates events against JSON schemas"""

    def __init__(self):
        self.version_manager = SchemaVersionManager()
        self.validators = {}

    def _get_validator(self, schema: Dict[str, Any]) -> Draft7Validator:
        """Get or create a validator for a schema"""
        schema_id = schema.get("$id", "unknown")
        if schema_id not in self.validators:
            self.validators[schema_id] = Draft7Validator(schema)
        return self.validators[schema_id]

    def validate_envelope(self, event_dict: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate event against envelope schema"""
        try:
            envelope_schema = self.version_manager.schema_registry.get("event-envelope")
            if not envelope_schema:
                return False, "Envelope schema not found"

            validator = self._get_validator(envelope_schema)
            validator.validate(event_dict)
            return True, None
        except ValidationError as e:
            return False, f"Envelope validation failed: {e.message}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"

    def validate_payload(self, event_type: EventType, data: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate event payload against event-specific schema"""
        try:
            schema = self.version_manager.get_schema(event_type)
            if not schema:
                logger.warning(f"No schema found for event type: {event_type.value}")
                return True, None  # Warn but don't fail

            validator = self._get_validator(schema)
            validator.validate(data)
            return True, None
        except ValidationError as e:
            return False, f"Payload validation failed for {event_type.value}: {e.message}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"

    def validate_event(self, event_dict: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate complete event (envelope + payload)"""
        # Validate envelope
        is_valid, error = self.validate_envelope(event_dict)
        if not is_valid:
            return is_valid, error

        # Validate payload
        try:
            event_type = EventType(event_dict.get("event_type"))
            is_valid, error = self.validate_payload(event_type, event_dict.get("data", {}))
            return is_valid, error
        except ValueError:
            return False, f"Invalid event type: {event_dict.get('event_type')}"


class EventSerializer:
    """Serializes and deserializes Phase V events"""

    def __init__(self):
        self.validator = EventValidator()
        self.version_manager = SchemaVersionManager()

    def serialize(self, event: Event) -> str:
        """
        Serialize an Event object to JSON string

        Args:
            event: Event instance to serialize

        Returns:
            JSON string representation

        Raises:
            ValueError: If event validation fails
        """
        event_dict = event.to_dict()

        # Validate before serialization
        is_valid, error = self.validator.validate_event(event_dict)
        if not is_valid:
            raise ValueError(f"Event validation failed: {error}")

        return json.dumps(event_dict, default=str)

    def deserialize(self, json_str: str, event_type: Optional[EventType] = None) -> Event:
        """
        Deserialize JSON string to Event object

        Args:
            json_str: JSON string to deserialize
            event_type: Optional event type for validation

        Returns:
            Event instance

        Raises:
            ValueError: If deserialization or validation fails
            json.JSONDecodeError: If JSON is invalid
        """
        try:
            event_dict = json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON: {str(e)}")

        # Validate
        is_valid, error = self.validator.validate_event(event_dict)
        if not is_valid:
            raise ValueError(f"Event validation failed: {error}")

        # Check event type if provided
        if event_type:
            parsed_type = EventType(event_dict.get("event_type"))
            if parsed_type != event_type:
                raise ValueError(
                    f"Event type mismatch: expected {event_type.value}, "
                    f"got {parsed_type.value}"
                )

        return Event.from_dict(event_dict)

    def deserialize_batch(self, json_lines: str) -> list[Event]:
        """
        Deserialize multiple JSON lines to Event objects (JSONL format)

        Args:
            json_lines: JSON lines string (one JSON object per line)

        Returns:
            List of Event instances

        Raises:
            ValueError: If any line fails validation
        """
        events = []
        for line_num, line in enumerate(json_lines.strip().split("\n"), 1):
            if not line.strip():
                continue
            try:
                events.append(self.deserialize(line))
            except (ValueError, json.JSONDecodeError) as e:
                raise ValueError(f"Failed to deserialize line {line_num}: {str(e)}")
        return events

    def validate(self, event_dict: Dict[str, Any]) -> bool:
        """
        Validate an event dictionary

        Args:
            event_dict: Dictionary to validate

        Returns:
            True if valid, False otherwise
        """
        is_valid, _ = self.validator.validate_event(event_dict)
        return is_valid

    def get_validation_errors(self, event_dict: Dict[str, Any]) -> list[str]:
        """
        Get all validation errors for an event

        Args:
            event_dict: Dictionary to validate

        Returns:
            List of error messages
        """
        errors = []

        # Envelope validation
        envelope_schema = self.version_manager.schema_registry.get("event-envelope")
        if envelope_schema:
            validator = Draft7Validator(envelope_schema)
            for error in validator.iter_errors(event_dict):
                errors.append(f"Envelope: {error.message} at {'.'.join(str(p) for p in error.path)}")

        # Payload validation
        try:
            event_type = EventType(event_dict.get("event_type"))
            schema = self.version_manager.get_schema(event_type)
            if schema:
                validator = Draft7Validator(schema)
                data = event_dict.get("data", {})
                for error in validator.iter_errors(data):
                    errors.append(f"Payload: {error.message} at {'.'.join(str(p) for p in error.path)}")
        except (ValueError, KeyError):
            pass

        return errors


# Singleton instance
_serializer_instance = None


def get_event_serializer() -> EventSerializer:
    """Get the singleton EventSerializer instance"""
    global _serializer_instance
    if _serializer_instance is None:
        _serializer_instance = EventSerializer()
    return _serializer_instance
