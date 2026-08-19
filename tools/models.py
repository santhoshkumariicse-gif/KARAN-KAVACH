import datetime
from typing import Any

from pydantic import BaseModel, Field

from core.evidence.models import SecurityFinding
from tools.enums import ScannerType


class ScanTarget(BaseModel):
    target_path: str
    target_type: str = "local_dir"
    exclude_paths: list[str] = Field(default_factory=list)


class ScanContext(BaseModel):
    job_id: str
    correlation_id: str
    execution_timeout_seconds: int = 300


class ScannerMetadata(BaseModel):
    scanner_name: str
    scanner_type: ScannerType
    version: str | None = None


class ScannerError(BaseModel):
    code: str
    message: str
    details: str | None = None


class ScanResult(BaseModel):
    metadata: ScannerMetadata
    target: ScanTarget
    status: str  # e.g., "SUCCESS", "FAILED", "TIMEOUT"
    findings: list[SecurityFinding] = Field(default_factory=list)
    errors: list[ScannerError] = Field(default_factory=list)
    execution_duration_seconds: float = 0.0
    started_at: datetime.datetime | None = None
    completed_at: datetime.datetime | None = None
    raw_output_reference: str | None = None
