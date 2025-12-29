# [T006] Shared Pydantic Schemas - Request/Response models
# Common data models used across Phase V microservices

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from .enums import EventSource, EventType, ReminderStatus, TaskPriority, TaskStatus


# ============================================================================
# Health Check Models
# ============================================================================


class HealthCheckResponse(BaseModel):
    """Service health check response"""

    status: str = Field(..., description="Health status: 'healthy' or 'unhealthy'")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    environment: str = Field(..., description="Environment: dev, staging, prod")


class ReadinessResponse(BaseModel):
    """Service readiness check response"""

    ready: bool = Field(..., description="Whether service is ready to serve traffic")
    dependencies: dict = Field(default_factory=dict, description="Status of dependencies")


# ============================================================================
# Error Models
# ============================================================================


class ErrorResponse(BaseModel):
    """Standard error response"""

    error: str = Field(..., description="Error code/type")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[dict] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = Field(None, description="Request ID for tracing")


class ValidationErrorResponse(BaseModel):
    """Validation error response"""

    error: str = "validation_error"
    message: str = "Validation failed"
    details: dict = Field(default_factory=dict, description="Field-level error details")


# ============================================================================
# Task Models (Task Service)
# ============================================================================


class TaskCreateRequest(BaseModel):
    """Create a new task"""

    title: str = Field(..., min_length=1, max_length=255, description="Task title")
    description: Optional[str] = Field(
        None, max_length=5000, description="Detailed task description"
    )
    due_date: Optional[datetime] = Field(None, description="Due date (ISO 8601 UTC)")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="Task priority")


class TaskUpdateRequest(BaseModel):
    """Update an existing task"""

    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=5000)
    due_date: Optional[datetime] = Field(None)
    priority: Optional[TaskPriority] = Field(None)
    status: Optional[TaskStatus] = Field(None)


class TaskResponse(BaseModel):
    """Task response object"""

    id: UUID = Field(..., description="Task ID")
    user_id: UUID = Field(..., description="Owner user ID")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None)
    due_date: Optional[datetime] = Field(None)
    priority: TaskPriority = Field(...)
    status: TaskStatus = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)
    deleted_at: Optional[datetime] = Field(None, description="Soft delete timestamp")
    recurring_pattern_id: Optional[UUID] = Field(None)
    parent_task_id: Optional[UUID] = Field(None)

    class Config:
        from_attributes = True


class TaskListResponse(BaseModel):
    """List of tasks with pagination"""

    items: list[TaskResponse] = Field(default_factory=list)
    total: int = Field(default=0)
    offset: int = Field(default=0)
    limit: int = Field(default=10)


# ============================================================================
# Reminder Models (Notification Service)
# ============================================================================


class ReminderCreateRequest(BaseModel):
    """Create a reminder for a task"""

    task_id: UUID = Field(..., description="Task ID")
    remind_at: datetime = Field(..., description="When to send reminder (ISO 8601 UTC)")
    due_at: Optional[datetime] = Field(None, description="Task due date reference")


class ReminderResponse(BaseModel):
    """Reminder response object"""

    id: UUID = Field(...)
    task_id: UUID = Field(...)
    user_id: UUID = Field(...)
    remind_at: datetime = Field(...)
    due_at: datetime = Field(...)
    status: ReminderStatus = Field(...)
    retry_count: int = Field(default=0)
    max_retries: int = Field(default=3)
    created_at: datetime = Field(...)

    class Config:
        from_attributes = True


# ============================================================================
# Event Models (Audit Service)
# ============================================================================


class TaskEventRequest(BaseModel):
    """Task event for publishing to Kafka"""

    task_id: UUID = Field(...)
    event_type: EventType = Field(...)
    event_data: dict = Field(...)
    user_id: UUID = Field(...)
    source: EventSource = Field(...)


class TaskEventResponse(BaseModel):
    """Task event response"""

    id: UUID = Field(...)
    task_id: UUID = Field(...)
    event_type: EventType = Field(...)
    event_data: dict = Field(...)
    timestamp: datetime = Field(...)
    user_id: UUID = Field(...)
    source: EventSource = Field(...)

    class Config:
        from_attributes = True


# ============================================================================
# Pagination & Query Models
# ============================================================================


class PaginationParams(BaseModel):
    """Standard pagination parameters"""

    offset: int = Field(default=0, ge=0, description="Result offset")
    limit: int = Field(default=10, ge=1, le=100, description="Results per page")


class TaskFilterParams(BaseModel):
    """Task filtering parameters"""

    status: Optional[TaskStatus] = Field(None)
    priority: Optional[TaskPriority] = Field(None)
    search: Optional[str] = Field(None, max_length=255, description="Full-text search")
    tag: Optional[str] = Field(None, description="Filter by tag")
    sort_by: Optional[str] = Field(
        default="created_at",
        description="Sort field: created_at, due_date, priority, updated_at",
    )
    sort_order: Optional[str] = Field(
        default="desc", description="Sort order: asc or desc"
    )
