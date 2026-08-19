from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, timezone
from uuid import UUID

class RawInput(BaseModel):
    """Initial request payload entering the system."""
    request_id: UUID
    raw_text: str
    source_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class NormalizedInput(BaseModel):
    """Output from the preprocessing layer."""
    original_text: str
    normalized_text: str
    transformation_trace: List[str] = Field(default_factory=list)

class FeatureVector(BaseModel):
    """Aggregated features extracted from the input."""
    dense_embeddings: List[float]
    statistical_metrics: Dict[str, float]
    lexical_markers: Dict[str, int]
    structural_flags: Dict[str, bool]

class DetectorResult(BaseModel):
    """Standardized output from a single detector."""
    detector_id: str
    risk_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    signal_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)

class EvaluationDecision(BaseModel):
    """Final decision output from the policy engine."""
    request_id: UUID
    final_risk_score: float = Field(ge=0.0, le=1.0)
    action: Literal["ALLOW", "SANITIZE", "RESTRICT", "BLOCK"]
    trigger_reasons: List[str] = Field(default_factory=list)
    audit_hash: str
