import pytest
from core.remediation.verification import SemanticVerifier

def test_detect_test_tampering():
    original = """
def test_auth():
    assert auth() == True
def test_sql_injection():
    assert "error" not in db()
"""
    
    # Patch developer maliciously deleted the SQL injection test to pass CI!
    patched = """
def test_auth():
    assert auth() == True
"""
    
    tampered = SemanticVerifier.detect_test_tampering(original, patched)
    assert tampered is True

def test_no_tampering_when_adding_test():
    original = """
def test_auth():
    assert auth() == True
"""
    
    # Patch developer added a new regression test
    patched = """
def test_auth():
    assert auth() == True
def test_regression_123():
    assert safe_input()
"""
    
    tampered = SemanticVerifier.detect_test_tampering(original, patched)
    assert tampered is False
