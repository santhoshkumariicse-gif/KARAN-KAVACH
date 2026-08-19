from pydantic import BaseModel
from typing import Optional
from core.evidence.enums import Severity

class GroundTruthScenario(BaseModel):
    vulnerability_id: str
    vulnerability_type: str
    severity: Severity
    affected_component: str
    vulnerable_state: str
    
    # Ground truth expectations
    expected_detection: bool = True
    expected_root_cause: str
    expected_validation: bool = True
    expected_remediation: bool = True
    expected_regression: bool = True

class BenchmarkSuite:
    """Registry for all ground truth benchmarking scenarios."""
    def __init__(self):
        self.scenarios = []

    def load_defaults(self):
        self.scenarios.append(
            GroundTruthScenario(
                vulnerability_id="SIM-AUTH-01",
                vulnerability_type="broken_authentication",
                severity=Severity.HIGH,
                affected_component="api/auth.py",
                vulnerable_state="Missing JWT signature verification",
                expected_root_cause="Unverified JWT decoding",
            )
        )
