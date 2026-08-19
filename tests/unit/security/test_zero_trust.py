import pytest
import time
from core.security.zero_trust import RBACEnforcer

def test_capability_token():
    # Issue token for 1 second
    token = RBACEnforcer.issue_token("fuzzer_agent", ["fuzzer_tool"], ["/api/login"], ["EXECUTE"], duration_sec=1)
    
    assert RBACEnforcer.verify_access(token, "fuzzer_tool", "/api/login", "EXECUTE") is True
    
    # Try unauthorized tool
    assert RBACEnforcer.verify_access(token, "file_reader", "/api/login", "EXECUTE") is False
    
    # Try unauthorized target
    assert RBACEnforcer.verify_access(token, "fuzzer_tool", "/etc/passwd", "EXECUTE") is False
    
    # Wait for expiry
    time.sleep(1.1)
    assert RBACEnforcer.verify_access(token, "fuzzer_tool", "/api/login", "EXECUTE") is False
