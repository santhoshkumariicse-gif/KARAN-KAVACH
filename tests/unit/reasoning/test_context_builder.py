import pytest
from core.evidence.enums import Severity
from core.evidence.models import (
    FindingClassification,
    FindingEvidence,
    FindingIdentity,
    FindingLocation,
    SecurityFinding,
)
from core.reasoning.context_builder import ReasoningContextBuilder

def test_context_builder_redacts_secrets():
    builder = ReasoningContextBuilder()
    
    finding = SecurityFinding(
        identity=FindingIdentity(fingerprint="test"),
        classification=FindingClassification(
            vulnerability_type="hardcoded_secret",
            severity=Severity.CRITICAL,
        ),
        location=FindingLocation(repository="test")
    )
    
    evidence = FindingEvidence(
        source="gitleaks",
        evidence_type="SECRET_SCAN",
        summary="Found a secret",
        normalized_evidence={"raw_line": "api_key = 'AKIAIOSFODNN7EXAMPLE'"}
    )
    finding.add_evidence(evidence)
    
    context = builder.build_context(finding, [])
    
    # Assert secret was redacted
    redacted_line = context.evidence[0]["normalized_evidence"]["raw_line"]
    assert "AKIAIOSFODNN7EXAMPLE" not in redacted_line
    assert "[REDACTED]" in redacted_line
