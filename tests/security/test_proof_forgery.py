import pytest
from core.evidence.enums import FindingStatus, Severity
from core.evidence.models import SecurityFinding, FindingIdentity, FindingClassification, FindingLocation
from core.remediation.models import RemediationArtifact, RemediationStatus
from core.regression.models import RegressionResult, ReplayResult, ReplayStatus, VerificationStatus
from core.assurance.engine import AssuranceEngine

def test_proof_engine_rejects_forged_unconfirmed_findings():
    engine = AssuranceEngine()
    
    # Attacker tries to pass a finding that was merely DETECTED, skipping validation
    finding = SecurityFinding(
        identity=FindingIdentity(fingerprint="test"),
        classification=FindingClassification(vulnerability_type="xss", severity=Severity.HIGH),
        location=FindingLocation(repository="test"),
        status=FindingStatus.DISCOVERED  # Not CONFIRMED!
    )
    
    patch = RemediationArtifact(
        proposal_id="p1", finding_id="f1", files_changed=[], diff_reference="123",
        status=RemediationStatus.APPLIED
    )
    
    # Even if tests and replay supposedly passed perfectly...
    regression = RegressionResult(
        patch_id="p1", tests_run=1, tests_passed=1, tests_failed=0,
        replay_result=ReplayResult(
            expected_behavior="safe", observed_behavior="safe", status=ReplayStatus.BLOCKED
        )
    )
    
    proof = engine.evaluate(finding, patch, regression)
    
    # It must fail because the system boundary requirement (original CONFIRMATION) was not met.
    assert proof.verification_status == VerificationStatus.FAILED
    assert any("never CONFIRMED" in str(r) for r in proof.evidence)

def test_proof_engine_rejects_failed_build_despite_blocked_replay():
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
    
    # Attacker proposes a patch that breaks the build, but claims the attack was blocked
    regression = RegressionResult(
        patch_id="p1", tests_run=1, tests_passed=0, tests_failed=1, # Build Failed!
        replay_result=ReplayResult(
            expected_behavior="safe", observed_behavior="safe", status=ReplayStatus.BLOCKED
        )
    )
    
    proof = engine.evaluate(finding, patch, regression)
    
    assert proof.verification_status == VerificationStatus.FAILED
    assert any("failures" in str(r) for r in proof.evidence)
