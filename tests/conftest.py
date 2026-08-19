import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from core.evidence.enums import Severity
from core.evidence.models import FindingClassification, FindingIdentity, SecurityFinding


@pytest.fixture
def api_client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def sample_finding() -> SecurityFinding:
    return SecurityFinding(
        identity=FindingIdentity(fingerprint="test-fingerprint"),
        classification=FindingClassification(
            vulnerability_type="SQL Injection",
            severity=Severity.HIGH,
        )
    )
