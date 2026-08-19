from fastapi.testclient import TestClient


def test_health_check(api_client: TestClient):
    response = api_client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "environment" in data
    assert "version" in data


def test_readiness_check(api_client: TestClient):
    response = api_client.get("/api/v1/readiness")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["dependencies"]["configuration"] == "ok"


def test_correlation_id_middleware(api_client: TestClient):
    # Send request without correlation ID
    response = api_client.get("/api/v1/health")
    assert response.status_code == 200
    
    # Should automatically assign correlation ID and Request ID
    assert "X-Correlation-ID" in response.headers
    assert "X-Request-ID" in response.headers
    
    # Send request with custom correlation ID
    custom_id = "test-correlation-123"
    response = api_client.get("/api/v1/health", headers={"X-Correlation-ID": custom_id})
    assert response.status_code == 200
    
    # Should echo custom correlation ID but generate new Request ID
    assert response.headers["X-Correlation-ID"] == custom_id
    assert "X-Request-ID" in response.headers
