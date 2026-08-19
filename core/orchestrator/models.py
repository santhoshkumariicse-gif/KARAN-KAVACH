import datetime
import uuid
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class JobState(str, Enum):
    CREATED = "CREATED"
    QUEUED = "QUEUED"
    DISCOVERING = "DISCOVERING"
    SCANNING = "SCANNING"
    ANALYZING = "ANALYZING"
    REASONING = "REASONING"
    VALIDATING = "VALIDATING"
    CONFIRMED = "CONFIRMED"
    PATCHING = "PATCHING"
    REGRESSION = "REGRESSION"
    REPLAYING = "REPLAYING"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    PAUSED = "PAUSED"


class JobEvent(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    event_type: str
    timestamp: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
    payload: dict[str, Any] = Field(default_factory=dict)


class SecurityJob(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    target_id: str
    workflow_id: str = "default_v1"
    status: JobState = JobState.CREATED
    current_stage: str = "init"
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
    started_at: datetime.datetime | None = None
    completed_at: datetime.datetime | None = None
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    policy_context: dict[str, Any] = Field(default_factory=dict)
    
    findings: list[str] = Field(default_factory=list)
    active_finding_id: str | None = None
    active_patch_id: str | None = None
