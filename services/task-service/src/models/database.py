# [T010-T014] SQLAlchemy Database Models
# Core domain models for Phase V Task Management Service

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, Text,
    Enum, ForeignKey, Table, Index, UniqueConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from enum import Enum as PyEnum

Base = declarative_base()


# ==================== Enums ====================

class TaskStatusEnum(str, PyEnum):
    """Task status enumeration"""
    New = "New"
    InProgress = "In Progress"
    Complete = "Complete"
    Archived = "Archived"


class TaskPriorityEnum(str, PyEnum):
    """Task priority enumeration"""
    Low = "Low"
    Medium = "Medium"
    High = "High"


class ReminderStatusEnum(str, PyEnum):
    """Reminder status enumeration"""
    Pending = "Pending"
    Sent = "Sent"
    Dismissed = "Dismissed"


class RecurrenceFrequencyEnum(str, PyEnum):
    """Recurrence frequency enumeration"""
    Daily = "Daily"
    Weekly = "Weekly"
    BiWeekly = "Bi-Weekly"
    Monthly = "Monthly"


class TaskEventTypeEnum(str, PyEnum):
    """Task event type enumeration"""
    Created = "Created"
    Updated = "Updated"
    Completed = "Completed"
    Archived = "Archived"
    Deleted = "Deleted"
    ReminderSet = "ReminderSet"
    ReminderSent = "ReminderSent"
    TagAdded = "TagAdded"
    TagRemoved = "TagRemoved"


# ==================== Association Tables ====================

task_tag_association = Table(
    'task_tag',
    Base.metadata,
    Column('task_id', String(36), ForeignKey('task.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', String(36), ForeignKey('tag.id', ondelete='CASCADE'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow, nullable=False),
    Index('idx_task_tag_task_id', 'task_id'),
    Index('idx_task_tag_tag_id', 'tag_id'),
)


# ==================== Core Tables ====================

class Task(Base):
    """
    Task entity - represents a single task in the system.

    Attributes:
        id: Unique task identifier (UUID v4)
        user_id: Owner of the task (from authentication context)
        title: Task title (required, max 255 chars)
        description: Task description (optional, up to 4000 chars)
        due_date: Optional due date and time
        priority: Task priority (Low/Medium/High)
        status: Current task status (New/In Progress/Complete/Archived)
        created_at: Timestamp when task was created
        updated_at: Timestamp of last update

    Relationships:
        reminders: One-to-many with Reminder
        events: One-to-many with TaskEvent
        tags: Many-to-many with Tag via task_tag association
    """
    __tablename__ = 'task'
    __table_args__ = (
        Index('idx_task_user_id', 'user_id'),
        Index('idx_task_status', 'status'),
        Index('idx_task_priority', 'priority'),
        Index('idx_task_due_date', 'due_date'),
        Index('idx_task_created_at', 'created_at'),
        Index('idx_task_user_status', 'user_id', 'status'),
        UniqueConstraint('id', name='uq_task_id'),
    )

    id = Column(String(36), primary_key=True, nullable=False)
    user_id = Column(String(36), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)
    priority = Column(Enum(TaskPriorityEnum), default=TaskPriorityEnum.Medium, nullable=False)
    status = Column(Enum(TaskStatusEnum), default=TaskStatusEnum.New, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    reminders = relationship("Reminder", back_populates="task", cascade="all, delete-orphan")
    events = relationship("TaskEvent", back_populates="task", cascade="all, delete-orphan")
    tags = relationship(
        "Tag",
        secondary=task_tag_association,
        back_populates="tasks",
        cascade="all"
    )

    def __repr__(self):
        return f"<Task(id={self.id}, title={self.title}, status={self.status})>"


class Reminder(Base):
    """
    Reminder entity - represents a reminder for a task.

    Attributes:
        id: Unique reminder identifier (UUID v4)
        task_id: Reference to Task (foreign key)
        user_id: Owner of the reminder
        reminder_time: When the reminder should be sent
        status: Current status (Pending/Sent/Dismissed)
        recurrence_rule_id: Optional recurrence configuration
        created_at: Timestamp when reminder was created
        updated_at: Timestamp of last update

    Relationships:
        task: Many-to-one with Task
        recurrence_rule: One-to-one or many-to-one with RecurrenceRule
    """
    __tablename__ = 'reminder'
    __table_args__ = (
        Index('idx_reminder_task_id', 'task_id'),
        Index('idx_reminder_user_id', 'user_id'),
        Index('idx_reminder_status', 'status'),
        Index('idx_reminder_time', 'reminder_time'),
        Index('idx_reminder_user_status', 'user_id', 'status'),
        UniqueConstraint('id', name='uq_reminder_id'),
    )

    id = Column(String(36), primary_key=True, nullable=False)
    task_id = Column(String(36), ForeignKey('task.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(String(36), nullable=False, index=True)
    reminder_time = Column(DateTime, nullable=False)
    status = Column(Enum(ReminderStatusEnum), default=ReminderStatusEnum.Pending, nullable=False)
    recurrence_rule_id = Column(String(36), ForeignKey('recurrence_rule.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    task = relationship("Task", back_populates="reminders")
    recurrence_rule = relationship("RecurrenceRule", back_populates="reminders")

    def __repr__(self):
        return f"<Reminder(id={self.id}, task_id={self.task_id}, status={self.status})>"


class RecurrenceRule(Base):
    """
    Recurrence Rule entity - configures recurring reminders.

    Attributes:
        id: Unique rule identifier (UUID v4)
        user_id: Owner of the rule
        frequency: Recurrence frequency (Daily/Weekly/Bi-Weekly/Monthly)
        interval: Repeat every N periods (1-365)
        end_date: Optional date when recurrence ends
        days_of_week: Bitmask for days (Mon=1, Tue=2, ..., Sun=64)
        created_at: Timestamp when rule was created
        updated_at: Timestamp of last update

    Relationships:
        reminders: One-to-many with Reminder
    """
    __tablename__ = 'recurrence_rule'
    __table_args__ = (
        Index('idx_recurrence_rule_user_id', 'user_id'),
        Index('idx_recurrence_rule_frequency', 'frequency'),
        UniqueConstraint('id', name='uq_recurrence_rule_id'),
    )

    id = Column(String(36), primary_key=True, nullable=False)
    user_id = Column(String(36), nullable=False, index=True)
    frequency = Column(Enum(RecurrenceFrequencyEnum), nullable=False)
    interval = Column(Integer, default=1, nullable=False)  # Repeat every N periods
    end_date = Column(DateTime, nullable=True)
    days_of_week = Column(Integer, default=0, nullable=False)  # Bitmask: Mon=1, Tue=2, ..., Sun=64
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    reminders = relationship("Reminder", back_populates="recurrence_rule")

    def __repr__(self):
        return f"<RecurrenceRule(id={self.id}, frequency={self.frequency})>"


class TaskEvent(Base):
    """
    Task Event entity - audit trail of all task changes (immutable).

    Attributes:
        id: Unique event identifier (UUID v4)
        task_id: Reference to Task (can be null if task deleted)
        user_id: User who triggered the event
        event_type: Type of event (Created/Updated/Completed/Deleted/etc)
        old_values: JSON string of previous values
        new_values: JSON string of new values
        changes: JSON string of specific field changes
        source: Source of event (API/Scheduled/System/etc)
        ip_address: IP address of request (if applicable)
        user_agent: User agent of request (if applicable)
        created_at: Timestamp when event occurred

    Notes:
        - This is an append-only table for compliance/audit purposes
        - No update or delete operations (only insert)
        - Events must be created via trigger or application logic
    """
    __tablename__ = 'task_event'
    __table_args__ = (
        Index('idx_task_event_task_id', 'task_id'),
        Index('idx_task_event_user_id', 'user_id'),
        Index('idx_task_event_type', 'event_type'),
        Index('idx_task_event_created_at', 'created_at'),
        Index('idx_task_event_user_created', 'user_id', 'created_at'),
        UniqueConstraint('id', name='uq_task_event_id'),
    )

    id = Column(String(36), primary_key=True, nullable=False)
    task_id = Column(String(36), ForeignKey('task.id', ondelete='SET NULL'), nullable=True)
    user_id = Column(String(36), nullable=False, index=True)
    event_type = Column(Enum(TaskEventTypeEnum), nullable=False)
    old_values = Column(Text, nullable=True)  # JSON string
    new_values = Column(Text, nullable=True)  # JSON string
    changes = Column(Text, nullable=True)  # JSON string of diffs
    source = Column(String(50), default="API", nullable=False)  # API, Scheduled, System, etc
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationships
    task = relationship("Task", back_populates="events")

    def __repr__(self):
        return f"<TaskEvent(id={self.id}, task_id={self.task_id}, type={self.event_type})>"


class Tag(Base):
    """
    Tag entity - for categorizing and organizing tasks.

    Attributes:
        id: Unique tag identifier (UUID v4)
        user_id: Owner of the tag
        name: Tag name (required, unique per user, max 50 chars)
        color: Hex color code for UI display (e.g., #FF5733)
        description: Optional tag description
        created_at: Timestamp when tag was created
        updated_at: Timestamp of last update

    Relationships:
        tasks: Many-to-many with Task via task_tag association
    """
    __tablename__ = 'tag'
    __table_args__ = (
        Index('idx_tag_user_id', 'user_id'),
        Index('idx_tag_name', 'name'),
        Index('idx_tag_user_name', 'user_id', 'name'),
        UniqueConstraint('user_id', 'name', name='uq_tag_user_name'),
        UniqueConstraint('id', name='uq_tag_id'),
    )

    id = Column(String(36), primary_key=True, nullable=False)
    user_id = Column(String(36), nullable=False, index=True)
    name = Column(String(50), nullable=False)
    color = Column(String(7), default="#808080", nullable=False)  # Hex color
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    tasks = relationship(
        "Task",
        secondary=task_tag_association,
        back_populates="tags"
    )

    def __repr__(self):
        return f"<Tag(id={self.id}, name={self.name})>"
