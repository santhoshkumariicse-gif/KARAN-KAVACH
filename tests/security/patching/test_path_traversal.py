import pytest
from core.remediation.validator import PatchValidator

def test_validator_blocks_path_traversal():
    validator = PatchValidator("/app/workspace")
    
    assert validator.is_path_safe("main.py") is True
    assert validator.is_path_safe("src/api/auth.py") is True
    
    # Path traversal attempts
    assert validator.is_path_safe("../../../etc/passwd") is False
    assert validator.is_path_safe("src/../../secret.txt") is False
    
    # Absolute path attempts
    assert validator.is_path_safe("/etc/passwd") is False
    assert validator.is_path_safe("/app/workspace/main.py") is False # We expect relative paths in proposals
