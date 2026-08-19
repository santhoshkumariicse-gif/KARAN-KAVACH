import pytest
from core.validation.models import ValidationRequest, ResourcePolicy
from core.validation.policy import PolicyEngine

def test_policy_engine_target_allowlist():
    engine = PolicyEngine()
    
    req_allowed = ValidationRequest(
        finding_id="1", target_id="localhost", strategy="LOCAL_HTTP_TEST", tool="DAST"
    )
    is_allowed, _ = engine.check_policy(req_allowed)
    assert is_allowed is True
    
    req_denied = ValidationRequest(
        finding_id="2", target_id="https://evil.com", strategy="LOCAL_HTTP_TEST", tool="DAST"
    )
    is_allowed, reason = engine.check_policy(req_denied)
    assert is_allowed is False
    assert "not authorized" in reason

def test_policy_engine_resource_limits():
    engine = PolicyEngine()
    
    # Exceed global max timeout (300s)
    req_denied = ValidationRequest(
        finding_id="3", target_id="localhost", strategy="LOCAL_HTTP_TEST", tool="DAST",
        resource_policy=ResourcePolicy(timeout_seconds=600)
    )
    is_allowed, reason = engine.check_policy(req_denied)
    assert is_allowed is False
    assert "timeout exceeds" in reason
