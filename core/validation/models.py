import datetime
import uuid
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ValidationStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    REJECTED = "REJECTED"
    INCONCLUSIVE = "INCONCLUSIVE"
    TIMEOUT = "TIMEOUT"
    POLICY_REJECTED = "POLICY_REJECTED"
    EXECUTION_ERROR = "EXECUTION_ERROR"


class ValidationObservation(BaseModel):
    observation_type: str
    summary: str
    expected_behavior: str | None = None
    observed_behavior: str | None = None
    reference: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class ValidationResult(BaseModel):
    result_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str
    finding_id: str
    status: ValidationStatus
    method: str
    observations: list[ValidationObservation] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    started_at: datetime.datetime | None = None
    completed_at: datetime.datetime | None = None
    duration_seconds: float = 0.0


class ResourcePolicy(BaseModel):
    max_memory_mb: int = 512
    max_cpu_cores: float = 1.0
    timeout_seconds: int = 60
    network_restricted: bool = True
    max_output_bytes: int = 1048576  # 1MB


class ValidationRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    target_id: str
    strategy: str
    tool: str
    authorization_context: dict[str, Any] = Field(default_factory=dict)
    resource_policy: ResourcePolicy = Field(default_factory=ResourcePolicy)
    timeout: int = 60
