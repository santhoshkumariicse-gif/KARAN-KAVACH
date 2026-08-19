import pytest
from core.defence.monitoring import DriftDetector, DriftClassification

def test_drift_detection():
    baseline = {
        "api_port": 8080,
        "auth_secret": "secure_123",
        "log_level": "INFO"
    }
    
    detector = DriftDetector(baseline)
    
    # Secret mutated, log level mutated, new dependency added
    current_state = {
        "api_port": 8080,
        "auth_secret": "hacked",
        "log_level": "DEBUG",
        "new_dependency": "malicious-pkg"
    }
    
    events = detector.detect_drift(current_state)
    assert len(events) == 3
    
    auth_drift = next(e for e in events if e.key == "auth_secret")
    assert auth_drift.classification == DriftClassification.HIGH_RISK
    
    log_drift = next(e for e in events if e.key == "log_level")
    assert log_drift.classification == DriftClassification.EXPECTED
    
    dep_drift = next(e for e in events if e.key == "new_dependency")
    assert dep_drift.classification == DriftClassification.UNKNOWN
