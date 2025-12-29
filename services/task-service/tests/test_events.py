#!/usr/bin/env python3
# [T019] Event Serialization and Schema Validation Tests

import pytest
import json
from src.events import get_event_serializer, EventValidator, SchemaVersionManager
from src.dapr.pubsub import Event, EventType


@pytest.mark.unit
class TestEventSerializer:
    """Tests for EventSerializer - serialization and validation"""

    def test_serialize_event_valid(self, sample_event):
        """Test serializing a valid event"""
        serializer = get_event_serializer()

        # Serialize event
        json_str = serializer.serialize(sample_event)

        # Should be valid JSON
        parsed = json.loads(json_str)
        assert parsed is not None
        assert parsed["event_type"] == "task.created"

    def test_deserialize_event_valid(self, sample_event_dict):
        """Test deserializing a valid event"""
        serializer = get_event_serializer()

        # Deserialize event
        json_str = json.dumps(sample_event_dict)
        event = serializer.deserialize(json_str)

        assert event.event_type == EventType.TASK_CREATED
        assert event.aggregate_id == "task-123"
        assert event.user_id == "user456"

    def test_deserialize_with_event_type_check(self, sample_event_dict):
        """Test deserialization with event type validation"""
        serializer = get_event_serializer()
        json_str = json.dumps(sample_event_dict)

        # Should succeed with matching type
        event = serializer.deserialize(json_str, EventType.TASK_CREATED)
        assert event.event_type == EventType.TASK_CREATED

        # Should fail with non-matching type
        with pytest.raises(ValueError, match="Event type mismatch"):
            serializer.deserialize(json_str, EventType.TASK_UPDATED)

    def test_serialize_invalid_event(self, sample_event_dict):
        """Test serializing an invalid event (missing required fields)"""
        serializer = get_event_serializer()

        # Remove required field
        del sample_event_dict["event_id"]

        # Should raise validation error
        with pytest.raises(ValueError, match="validation failed"):
            serializer.serialize(Event.from_dict(sample_event_dict))

    def test_deserialize_invalid_json(self):
        """Test deserializing invalid JSON"""
        serializer = get_event_serializer()

        with pytest.raises(ValueError, match="Invalid JSON"):
            serializer.deserialize("{invalid json}")

    def test_deserialize_batch_jsonl(self, sample_event_dict):
        """Test deserializing JSONL (multiple events)"""
        serializer = get_event_serializer()

        # Create multiple events
        event1 = sample_event_dict.copy()
        event2 = sample_event_dict.copy()
        event2["event_type"] = "task.updated"
        event2["event_id"] = "550e8400-e29b-41d4-a716-446655440001"

        # Create JSONL format
        jsonl = json.dumps(event1) + "\n" + json.dumps(event2)

        # Deserialize batch
        events = serializer.deserialize_batch(jsonl)

        assert len(events) == 2
        assert events[0].event_type == EventType.TASK_CREATED
        assert events[1].event_type == EventType.TASK_UPDATED

    def test_validate_event_success(self, sample_event_dict):
        """Test event validation success"""
        serializer = get_event_serializer()

        assert serializer.validate(sample_event_dict) is True

    def test_validate_event_failure(self, sample_event_dict):
        """Test event validation failure"""
        serializer = get_event_serializer()

        # Remove required field
        del sample_event_dict["event_type"]

        assert serializer.validate(sample_event_dict) is False

    def test_get_validation_errors(self, sample_event_dict):
        """Test getting validation error messages"""
        serializer = get_event_serializer()

        # Create invalid event (missing data field)
        invalid_event = sample_event_dict.copy()
        del invalid_event["data"]

        errors = serializer.get_validation_errors(invalid_event)

        assert len(errors) > 0
        assert any("data" in error for error in errors)


@pytest.mark.unit
class TestEventValidator:
    """Tests for EventValidator - schema validation"""

    def test_validate_envelope_success(self, sample_event_dict):
        """Test valid event envelope"""
        validator = EventValidator()
        is_valid, error = validator.validate_envelope(sample_event_dict)

        assert is_valid is True
        assert error is None

    def test_validate_envelope_missing_required_field(self, sample_event_dict):
        """Test envelope with missing required field"""
        validator = EventValidator()
        del sample_event_dict["event_type"]

        is_valid, error = validator.validate_envelope(sample_event_dict)

        assert is_valid is False
        assert error is not None

    def test_validate_envelope_invalid_uuid(self, sample_event_dict):
        """Test envelope with invalid UUID format"""
        validator = EventValidator()
        sample_event_dict["event_id"] = "not-a-uuid"

        is_valid, error = validator.validate_envelope(sample_event_dict)

        assert is_valid is False

    def test_validate_payload_success(self, sample_event_dict):
        """Test valid event payload"""
        validator = EventValidator()
        event_type = EventType.TASK_CREATED
        data = sample_event_dict["data"]

        is_valid, error = validator.validate_payload(event_type, data)

        assert is_valid is True

    def test_validate_payload_missing_required_field(self, sample_event_dict):
        """Test payload with missing required field"""
        validator = EventValidator()
        event_type = EventType.TASK_CREATED
        data = sample_event_dict["data"].copy()
        del data["task_id"]  # Required field

        is_valid, error = validator.validate_payload(event_type, data)

        assert is_valid is False

    def test_validate_complete_event(self, sample_event_dict):
        """Test validating complete event (envelope + payload)"""
        validator = EventValidator()

        is_valid, error = validator.validate_event(sample_event_dict)

        assert is_valid is True

    def test_validate_complete_event_invalid_type(self, sample_event_dict):
        """Test complete validation with invalid event type"""
        validator = EventValidator()
        sample_event_dict["event_type"] = "invalid.event"

        is_valid, error = validator.validate_event(sample_event_dict)

        assert is_valid is False


@pytest.mark.unit
class TestSchemaVersionManager:
    """Tests for SchemaVersionManager - schema loading and versioning"""

    def test_load_schemas(self):
        """Test schema loading from disk"""
        manager = SchemaVersionManager()

        # Should have loaded envelope schema
        envelope = manager.schema_registry.get("event-envelope")
        assert envelope is not None
        assert envelope.get("title") == "Event Envelope"

    def test_get_schema(self):
        """Test retrieving schema for event type"""
        manager = SchemaVersionManager()

        # Get schema for task.created
        schema = manager.get_schema(EventType.TASK_CREATED)

        assert schema is not None
        assert "task_id" in schema.get("properties", {})

    def test_is_compatible_matching_major(self):
        """Test version compatibility check - matching major version"""
        manager = SchemaVersionManager()

        # 1.1 should be compatible with 1.0
        assert manager.is_compatible("1.0", "1.1") is True

        # 1.1 should be compatible with 1.1
        assert manager.is_compatible("1.1", "1.1") is True

    def test_is_compatible_different_major(self):
        """Test version compatibility check - different major version"""
        manager = SchemaVersionManager()

        # 2.0 should NOT be compatible with 1.0
        assert manager.is_compatible("1.0", "2.0") is False

    def test_is_compatible_lower_minor(self):
        """Test version compatibility check - lower minor version"""
        manager = SchemaVersionManager()

        # 1.0 should NOT be compatible with 1.1 (downgrade)
        assert manager.is_compatible("1.1", "1.0") is False


@pytest.mark.unit
class TestEventTypes:
    """Tests for event type definitions"""

    def test_all_event_types_defined(self):
        """Test that all expected event types are defined"""
        expected_types = {
            "task.created",
            "task.updated",
            "task.completed",
            "task.archived",
            "task.deleted",
            "reminder.created",
            "reminder.sent",
            "reminder.dismissed",
            "tag.created",
            "tag.deleted",
            "task.tagged",
            "task.untagged",
            "audit.log",
        }

        actual_types = {e.value for e in EventType}

        assert expected_types == actual_types

    def test_event_type_enum_values(self):
        """Test event type enum values"""
        assert EventType.TASK_CREATED.value == "task.created"
        assert EventType.TASK_UPDATED.value == "task.updated"
        assert EventType.REMINDER_SENT.value == "reminder.sent"
        assert EventType.AUDIT_LOG.value == "audit.log"


@pytest.mark.asyncio
@pytest.mark.integration
class TestEventRoundTrip:
    """Integration tests for event serialization round-trip"""

    async def test_event_serialize_deserialize_roundtrip(self, sample_event):
        """Test serializing and deserializing an event"""
        serializer = get_event_serializer()

        # Serialize
        json_str = serializer.serialize(sample_event)

        # Deserialize
        event_recovered = serializer.deserialize(json_str)

        # Compare
        assert event_recovered.event_type == sample_event.event_type
        assert event_recovered.aggregate_id == sample_event.aggregate_id
        assert event_recovered.user_id == sample_event.user_id
        assert event_recovered.data == sample_event.data

    async def test_multiple_event_types_roundtrip(self):
        """Test round-trip for multiple event types"""
        serializer = get_event_serializer()

        event_types = [
            EventType.TASK_CREATED,
            EventType.TASK_UPDATED,
            EventType.TASK_COMPLETED,
            EventType.REMINDER_SENT,
        ]

        for event_type in event_types:
            event = Event(
                event_type=event_type,
                aggregate_id="test-123",
                user_id="user456",
                data={"test_field": "value"}
            )

            json_str = serializer.serialize(event)
            recovered = serializer.deserialize(json_str)

            assert recovered.event_type == event_type
