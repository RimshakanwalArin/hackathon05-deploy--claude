# [T006] Task Service - Health Check Tests

import pytest


class TestHealthEndpoints:
    """Tests for health check endpoints"""

    def test_health_check(self, client):
        """Test liveness probe endpoint"""
        response = client.get("/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "task-service"
        assert "version" in data
        assert "timestamp" in data
        assert "environment" in data

    def test_readiness_check(self, client):
        """Test readiness probe endpoint"""
        response = client.get("/ready")
        assert response.status_code == 200

        data = response.json()
        assert "ready" in data
        assert "dependencies" in data

    def test_root_endpoint(self, client):
        """Test root information endpoint"""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert data["service"] == "task-service"
        assert "version" in data
        assert "environment" in data
        assert "endpoints" in data

    def test_metrics_endpoint(self, client):
        """Test Prometheus metrics endpoint"""
        response = client.get("/metrics")
        # Metrics endpoint returns text/plain with Prometheus format
        assert response.status_code == 200


class TestErrorHandling:
    """Tests for error handling"""

    def test_404_not_found(self, client):
        """Test 404 error for non-existent endpoint"""
        response = client.get("/nonexistent")
        assert response.status_code == 404

    def test_not_implemented_endpoints(self, client):
        """Test that task endpoints are not yet implemented"""
        endpoints = [
            ("POST", "/tasks"),
            ("GET", "/tasks"),
            ("GET", "/tasks/123e4567-e89b-12d3-a456-426614174000"),
            ("PUT", "/tasks/123e4567-e89b-12d3-a456-426614174000"),
            ("DELETE", "/tasks/123e4567-e89b-12d3-a456-426614174000"),
            ("POST", "/tasks/123e4567-e89b-12d3-a456-426614174000/complete"),
        ]

        for method, endpoint in endpoints:
            if method == "POST":
                response = client.post(endpoint)
            elif method == "GET":
                response = client.get(endpoint)
            elif method == "PUT":
                response = client.put(endpoint)
            elif method == "DELETE":
                response = client.delete(endpoint)

            assert response.status_code == 501  # Not Implemented
            assert "Phase 3" in response.json()["message"]
