import datetime
import uuid
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from core.evidence.enums import (
    EvidenceType,
    FindingStatus,
    RemediationStatus,
    RegressionStatus,
    Severity,
    ValidationStatus,
)


class FindingIdentity(BaseModel):
    finding_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    fingerprint: str
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
    updated_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))


class FindingClassification(BaseModel):
    vulnerability_type: str
    cwe: str | None = None
    owasp_category: str | None = None
    severity: Severity


class FindingLocation(BaseModel):
    repository: str | None = None
    file: str | None = None
    line: int | None = None
    column: int | None = None
    function: str | None = None
    module: str | None = None


class FindingEvidence(BaseModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source: str
    evidence_type: EvidenceType
    summary: str
    raw_reference: str | None = None
    normalized_evidence: dict[str, Any] | None = None
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))


class FindingReasoning(BaseModel):
    confidence: float = Field(ge=0.0, le=1.0)
    attack_surface: str | None = None
    root_cause: str | None = None
    attack_hypothesis: str | None = None
    reasoning_summary: str | None = None


class ValidationRecord(BaseModel):
    status: ValidationStatus = ValidationStatus.NOT_STARTED
    method: str | None = None
    started_at: datetime.datetime | None = None
    completed_at: datetime.datetime | None = None
    evidence_references: list[str] = Field(default_factory=list)
    reproduction_reference: str | None = None


class RemediationRecord(BaseModel):
    status: RemediationStatus = RemediationStatus.NOT_REQUIRED
    patch_reference: str | None = None
    summary: str | None = None
    changed_files: list[str] = Field(default_factory=list)
    test_references: list[str] = Field(default_factory=list)


class RegressionRecord(BaseModel):
    status: RegressionStatus = RegressionStatus.NOT_STARTED
    tests_run: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    execution_time: float | None = None
    proof_reference: str | None = None


class SecurityFinding(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    status: FindingStatus = FindingStatus.DISCOVERED
    identity: FindingIdentity
    classification: FindingClassification
    location: FindingLocation = Field(default_factory=FindingLocation)
    evidence: list[FindingEvidence] = Field(default_factory=list)
    reasoning: FindingReasoning | None = None
    validation: ValidationRecord = Field(default_factory=ValidationRecord)
    remediation: RemediationRecord = Field(default_factory=RemediationRecord)
    regression: RegressionRecord = Field(default_factory=RegressionRecord)

    def add_evidence(self, evidence: FindingEvidence) -> None:
        """Add a new evidence record and update timestamp."""
        self.evidence.append(evidence)
        self.identity.updated_at = datetime.datetime.now(datetime.UTC)
