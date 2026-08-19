from pydantic import ValidationError
import pytest

from core.evidence.enums import EvidenceType, FindingStatus, Severity
from core.evidence.models import (
    FindingClassification,
    FindingEvidence,
    FindingIdentity,
    SecurityFinding,
)


def test_finding_creation_success(sample_finding: SecurityFinding):
    assert sample_finding.status == FindingStatus.DISCOVERED
    assert sample_finding.identity.fingerprint == "test-fingerprint"
    assert sample_finding.classification.severity == Severity.HIGH
    assert sample_finding.identity.finding_id is not None
    assert sample_finding.identity.created_at is not None
    assert sample_finding.identity.updated_at is not None


def test_finding_validation_missing_fields():
    with pytest.raises(ValidationError):
        SecurityFinding(
            # Missing identity
            classification=FindingClassification(
                vulnerability_type="XSS",
                severity=Severity.MEDIUM,
            )
        )


def test_add_evidence_updates_timestamp(sample_finding: SecurityFinding):
    initial_updated_at = sample_finding.identity.updated_at
    
    evidence = FindingEvidence(
        source="Semgrep",
        evidence_type=EvidenceType.STATIC_ANALYSIS,
        summary="Found SQL injection",
    )
    
    sample_finding.add_evidence(evidence)
    
    assert len(sample_finding.evidence) == 1
    assert sample_finding.evidence[0].source == "Semgrep"
    assert sample_finding.identity.updated_at >= initial_updated_at


def test_serialization(sample_finding: SecurityFinding):
    data = sample_finding.model_dump(mode="json")
    
    assert data["status"] == "DISCOVERED"
    assert data["identity"]["fingerprint"] == "test-fingerprint"
    assert data["classification"]["severity"] == "HIGH"
    
    # Deserialization
    loaded_finding = SecurityFinding.model_validate(data)
    assert loaded_finding.identity.finding_id == sample_finding.identity.finding_id
