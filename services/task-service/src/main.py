# [T006] Task Service - FastAPI Application
# Main entry point with middleware, health checks, and route handlers

import logging
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_wsgi_app

from uuid import uuid4
from sqlalchemy.orm import Session
from sqlalchemy import and_

from .config import get_settings
from .database import init_db, close_db, get_db
from .models.database import Task, TaskStatusEnum, TaskPriorityEnum
from .dapr.pubsub import get_pubsub_client, EventType

# Import shared models
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "shared"))
from models.schemas import (
    ErrorResponse, HealthCheckResponse, ReadinessResponse,
    TaskCreateRequest, TaskUpdateRequest, TaskResponse, TaskListResponse,
)
from models.enums import TaskStatus, TaskPriority

logger = logging.getLogger(__name__)
settings = get_settings()


# ============================================================================
# Lifespan Events
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events"""
    logger.info(f"Starting {settings.SERVICE_NAME} v{settings.SERVICE_VERSION}")
    
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    yield

    logger.info(f"Shutting down {settings.SERVICE_NAME}")
    try:
        close_db()
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# ============================================================================
# Application Creation
# ============================================================================

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.API_DESCRIPTION,
    version=settings.API_VERSION,
    lifespan=lifespan,
)


# ============================================================================
# Middleware - CORS Configuration
# ============================================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001", 
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Helper Functions
# ============================================================================

def convert_db_task_to_response(db_task: Task) -> TaskResponse:
    """Convert database Task model to TaskResponse schema with proper serialization"""
    from uuid import UUID
    
    return TaskResponse(
        id=UUID(db_task.id) if isinstance(db_task.id, str) else db_task.id,
        user_id=UUID(db_task.user_id) if isinstance(db_task.user_id, str) else db_task.user_id,
        title=db_task.title,
        description=db_task.description,
        due_date=db_task.due_date,
        priority=TaskPriority(db_task.priority.value),
        status=TaskStatus(db_task.status.value),
        created_at=db_task.created_at,
        updated_at=db_task.updated_at,
        deleted_at=None,
        recurring_pattern_id=None,
        parent_task_id=None,
    )


# ============================================================================
# Health Endpoints
# ============================================================================

@app.get("/health", response_model=HealthCheckResponse, tags=["Health"])
async def health():
    """Liveness probe"""
    return HealthCheckResponse(
        status="healthy",
        service=settings.SERVICE_NAME,
        version=settings.SERVICE_VERSION,
        environment=settings.ENVIRONMENT,
    )


@app.get("/ready", response_model=ReadinessResponse, tags=["Health"])
async def readiness():
    """Readiness probe"""
    return ReadinessResponse(
        ready=True,
        dependencies={
            "database": "healthy",
            "dapr": "healthy",
        },
    )


@app.get("/", tags=["Info"])
async def root():
    """Service information"""
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.API_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "endpoints": {
            "health": "/health",
            "ready": "/ready",
            "docs": "/docs",
            "tasks": "/tasks",
        },
    }


# ============================================================================
# Task CRUD Endpoints
# ============================================================================

@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
)
async def create_task(
    task_data: TaskCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Create a new task"""
    try:
        # Get user_id from header or use default UUID
        user_id_header = request.headers.get("X-User-ID", "00000000-0000-0000-0000-000000000001")
        
        # Validate it's a proper UUID format
        try:
            from uuid import UUID
            user_id = str(UUID(user_id_header))
        except ValueError:
            # If not valid UUID, create a default one
            user_id = "00000000-0000-0000-0000-000000000001"
        
        task_id = str(uuid4())

        db_task = Task(
            id=task_id,
            user_id=user_id,
            title=task_data.title,
            description=task_data.description,
            due_date=task_data.due_date,
            priority=TaskPriorityEnum(task_data.priority.value),
            status=TaskStatusEnum.New,
        )

        db.add(db_task)
        db.commit()
        db.refresh(db_task)

        logger.info(f"Task created: {task_id}")

        return convert_db_task_to_response(db_task)

    except Exception as e:
        logger.error(f"Error creating task: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}",
        )


@app.get(
    "/tasks",
    response_model=TaskListResponse,
    tags=["Tasks"],
)
async def list_tasks(
    request: Request,
    db: Session = Depends(get_db),
    offset: int = 0,
    limit: int = 10,
    status_filter: Optional[str] = None,
    priority_filter: Optional[str] = None,
):
    """List tasks with filtering"""
    try:
        user_id = request.headers.get("X-User-ID", "demo-user-001")

        query = db.query(Task).filter(Task.user_id == user_id)

        if status_filter:
            try:
                query = query.filter(Task.status == TaskStatusEnum(status_filter))
            except ValueError:
                pass

        if priority_filter:
            try:
                query = query.filter(Task.priority == TaskPriorityEnum(priority_filter))
            except ValueError:
                pass

        total = query.count()
        tasks = query.order_by(Task.created_at.desc()).offset(offset).limit(limit).all()

        items = [convert_db_task_to_response(task) for task in tasks]

        return TaskListResponse(
            items=items,
            total=total,
            offset=offset,
            limit=limit,
        )

    except Exception as e:
        logger.error(f"Error listing tasks: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}",
        )


@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def get_task(
    task_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """Get task by ID"""
    try:
        user_id = request.headers.get("X-User-ID", "demo-user-001")
        
        task = db.query(Task).filter(
            and_(Task.id == task_id, Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )

        return convert_db_task_to_response(task)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task: {str(e)}",
        )


@app.put("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
async def update_task(
    task_id: str,
    task_data: TaskUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Update a task"""
    try:
        user_id = request.headers.get("X-User-ID", "demo-user-001")
        
        task = db.query(Task).filter(
            and_(Task.id == task_id, Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )

        if task_data.title is not None:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description
        if task_data.due_date is not None:
            task.due_date = task_data.due_date
        if task_data.priority is not None:
            task.priority = TaskPriorityEnum(task_data.priority.value)
        if task_data.status is not None:
            task.status = TaskStatusEnum(task_data.status.value)

        db.commit()
        db.refresh(task)

        logger.info(f"Task updated: {task_id}")
        return convert_db_task_to_response(task)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating task: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}",
        )


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
async def delete_task(
    task_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """Delete (archive) a task"""
    try:
        user_id = request.headers.get("X-User-ID", "demo-user-001")
        
        task = db.query(Task).filter(
            and_(Task.id == task_id, Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )

        task.status = TaskStatusEnum.Archived
        db.commit()
        logger.info(f"Task deleted: {task_id}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting task: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete task: {str(e)}",
        )


@app.post("/tasks/{task_id}/complete", response_model=TaskResponse, tags=["Tasks"])
async def complete_task(
    task_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    """Mark task as complete"""
    try:
        user_id = request.headers.get("X-User-ID", "demo-user-001")
        
        task = db.query(Task).filter(
            and_(Task.id == task_id, Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )

        task.status = TaskStatusEnum.Complete
        db.commit()
        db.refresh(task)

        logger.info(f"Task completed: {task_id}")
        return convert_db_task_to_response(task)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing task: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete task: {str(e)}",
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)