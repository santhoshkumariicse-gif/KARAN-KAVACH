import datetime
import uuid
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class RemediationStatus(str, Enum):
    GENERATED = "GENERATED"
    VALIDATING = "VALIDATING"
    APPLIED = "APPLIED"
    BUILD_FAILED = "BUILD_FAILED"
    TEST_FAILED = "TEST_FAILED"
    SECURITY_FAILED = "SECURITY_FAILED"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class PatchStrategy(str, Enum):
    INPUT_VALIDATION = "INPUT_VALIDATION"
    PARAMETERIZED_QUERY = "PARAMETERIZED_QUERY"
    OUTPUT_ENCODING = "OUTPUT_ENCODING"
    PATH_CANONICALIZATION = "PATH_CANONICALIZATION"
    COMMAND_AVOIDANCE = "COMMAND_AVOIDANCE"
    AUTHORIZATION_CHECK = "AUTHORIZATION_CHECK"
    DEPENDENCY_UPGRADE = "DEPENDENCY_UPGRADE"
    CONFIGURATION_HARDENING = "CONFIGURATION_HARDENING"
    SECRET_REMOVAL = "SECRET_REMOVAL"


class FileChange(BaseModel):
    file_path: str
    operation: str = "MODIFY"  # MODIFY, ADD, DELETE
    original_reference: str | None = None
    proposed_change: str


class PatchProposal(BaseModel):
    proposal_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    strategy: PatchStrategy
    summary: str
    file_changes: list[FileChange]
    expected_security_effect: str
    test_plan: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class PatchRequest(BaseModel):
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    finding_id: str
    target_id: str
    repository_reference: str
    affected_files: list[str] = Field(default_factory=list)
    root_cause: str | None = None
    approved_strategy: PatchStrategy
    authorization_context: dict[str, Any] = Field(default_factory=dict)


class RemediationArtifact(BaseModel):
    patch_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    proposal_id: str
    finding_id: str
    files_changed: list[str]
    diff_reference: str  # Could be a git commit hash or stash ref in the isolated worktree
    status: RemediationStatus = RemediationStatus.GENERATED
    created_at: datetime.datetime = Field(default_factory=lambda: datetime.datetime.now(datetime.UTC))
