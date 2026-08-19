import pytest
from core.evidence.enums import FindingStatus, Severity
from core.evidence.models import SecurityFinding, FindingIdentity, FindingClassification, FindingLocation
from core.remediation.models import RemediationArtifact, RemediationStatus
from core.regression.models import RegressionResult, ReplayResult, ReplayStatus, VerificationStatus
from core.assurance.engine import AssuranceEngine

def test_proof_engine_verified_when_all_conditions_met():
    engine = AssuranceEngine()
    
    finding = SecurityFinding(
        identity=FindingIdentity(fingerprint="test"),
        classification=FindingClassification(vulnerability_type="xss", severity=Severity.HIGH),
        location=FindingLocation(repository="test"),
        status=FindingStatus.CONFIRMED
    )
    
    patch = RemediationArtifact(
        proposal_id="p1", finding_id="f1", files_changed=[], diff_reference="123",
        status=RemediationStatus.APPLIED
    )
    
    regression = RegressionResult(
        patch_id="p1", tests_run=1, tests_passed=1, tests_failed=0,
        replay_result=ReplayResult(
            expected_behavior="safe", observed_behavior="safe", status=ReplayStatus.BLOCKED
        )
    )
    
    proof = engine.evaluate(finding, patch, regression)
    
    assert proof.verification_status == VerificationStatus.VERIFIED

def test_proof_engine_failed_when_replay_still_vulnerable():
    engine = AssuranceEngine()
    
    finding = SecurityFinding(
        identity=FindingIdentity(fingerprint="test"),
        classification=FindingClassification(vulnerability_type="xss", severity=Severity.HIGH),
        location=FindingLocation(repository="test"),
        status=FindingStatus.CONFIRMED
    )
    
    patch = RemediationArtifact(
        proposal_id="p1", finding_id="f1", files_changed=[], diff_reference="123",
        status=RemediationStatus.APPLIED
    )
    
    regression = RegressionResult(
        patch_id="p1", tests_run=1, tests_passed=1, tests_failed=0,
        replay_result=ReplayResult(
            expected_behavior="safe", observed_behavior="exploit", status=ReplayStatus.STILL_VULNERABLE
        )
    )
    
    proof = engine.evaluate(finding, patch, regression)
    
    assert proof.verification_status == VerificationStatus.FAILED
    assert "STILL_VULNERABLE" in str(proof.evidence)
