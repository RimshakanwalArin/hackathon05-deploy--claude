# [T006] Task Service - Test Configuration
# Pytest fixtures and configuration

import pytest
from fastapi.testclient import TestClient

# Import after setting up path
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.main import app


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def sample_task_data():
    """Sample task data for testing"""
    return {
        "title": "Test Task",
        "description": "A test task for unit testing",
        "priority": "High",
        "due_date": "2025-12-31T23:59:59Z",
    }


@pytest.fixture
def sample_reminder_data():
    """Sample reminder data for testing"""
    return {
        "task_id": "550e8400-e29b-41d4-a716-446655440000",
        "remind_at": "2025-12-31T09:00:00Z",
        "due_at": "2025-12-31T23:59:59Z",
    }
