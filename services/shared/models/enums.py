# [T006] Shared Enums - Task Service, Notification Service, Audit Service
# Common enumeration types used across Phase V microservices

from enum import Enum


class TaskStatus(str, Enum):
    """Task lifecycle status"""
    NEW = "New"
    IN_PROGRESS = "In Progress"
    COMPLETE = "Complete"
    ARCHIVED = "Archived"


class TaskPriority(str, Enum):
    """Task priority levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ReminderStatus(str, Enum):
    """Reminder delivery status"""
    PENDING = "pending"
    SENT = "sent"
    ACKNOWLEDGED = "acknowledged"
    FAILED = "failed"


class RecurrenceFrequency(str, Enum):
    """Recurring task frequency"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    CUSTOM = "custom"


class EventType(str, Enum):
    """Task event types for audit trail"""
    CREATED = "created"
    UPDATED = "updated"
    COMPLETED = "completed"
    DELETED = "deleted"
    ARCHIVED = "archived"


class EventSource(str, Enum):
    """Source of event (who triggered it)"""
    USER = "user"
    SYSTEM = "system"
    API = "api"
