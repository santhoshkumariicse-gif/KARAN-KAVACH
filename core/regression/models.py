import datetime
import uuid
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ReplayStatus(str, Enum):
    BLOCKED = "BLOCKED"
    STILL_VULNERABLE = "STILL_VULNERABLE"
    INCONCLUSIVE = "INCONCLUSIVE"
    ERROR = "ERROR"


class ReplayResult(BaseModel):
    expected_behavior: str
    observed_behavior: str
    status: ReplayStatus
    evidence_reference: str | None = None
    duration_seconds: float = 0.0


class VerificationStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    INCONCLUSIVE = "INCONCLUSIVE"


class RegressionResult(BaseModel):
    regression_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    patch_id: str
    tests_run: int = 0
    tests_passed: int = 0
    tests_failed: int = 0
    tests_skipped: int = 0
    duration_seconds: float = 0.0
    replay_result: ReplayResult | None = None


class ProofArtifact(BaseModel):
    proof_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    patch_id: str
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    tests: dict[str, Any] = Field(default_factory=dict)
    replay: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
