import datetime
import uuid
from typing import Any

from pydantic import BaseModel, Field

from core.evidence.enums import Severity


class ReasoningDecision(BaseModel):
    decision_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    vulnerability_type: str
    hypothesis: str
    root_cause: str | None = None
    attack_surface: str | None = None
    confidence: float = Field(ge=0.0, le=1.0, description="AI_HYPOTHESIS_CONFIDENCE")
    severity_assessment: Severity
    supporting_evidence: list[str] = Field(default_factory=list)
    contradicting_evidence: list[str] = Field(default_factory=list)
    missing_evidence: list[str] = Field(default_factory=list)
    validation_required: bool
    validation_strategy: str | None = None
    recommended_tools: list[str] = Field(default_factory=list)
    reasoning_summary: str


class ReasoningContext(BaseModel):
    finding: dict[str, Any]
    evidence: list[dict[str, Any]]
    relationships: list[dict[str, Any]]
    metadata: dict[str, Any] = Field(default_factory=dict)


class ReasoningAudit(BaseModel):
    reasoning_id: str
    finding_id: str
    model_provider: str
    model_version: str
    prompt_version: str
    input_evidence_ids: list[str]
    decision: ReasoningDecision | None
    error: str | None = None
    timestamp: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
    duration_seconds: float
