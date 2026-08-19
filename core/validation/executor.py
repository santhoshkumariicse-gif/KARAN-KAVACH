import datetime
import time

import structlog

from core.evidence.enums import EvidenceType
from core.evidence.models import FindingEvidence
from core.evidence.repository import EvidenceRepository
from core.validation.models import (
    ValidationObservation,
    ValidationRequest,
    ValidationResult,
    ValidationStatus,
)
from core.validation.policy import PolicyEngine
from core.validation.sandbox import SandboxProvider

logger = structlog.get_logger(__name__)


class ValidationExecutor:
    """Safely executes validation requests using the policy engine and sandbox."""

    def __init__(self, policy_engine: PolicyEngine, sandbox: SandboxProvider, evidence_repo: EvidenceRepository) -> None:
        self.policy = policy_engine
        self.sandbox = sandbox
        self.evidence_repo = evidence_repo

    async def execute(self, request: ValidationRequest) -> ValidationResult:
        started_at = datetime.datetime.now(datetime.UTC)
        start_time = time.perf_counter()
        
        logger.info("VALIDATION_PLANNED", request_id=request.request_id, finding_id=request.finding_id)

        # 1. Check Policy
        is_allowed, reason = self.policy.check_policy(request)
        if not is_allowed:
            logger.warning("VALIDATION_POLICY_REJECTED", request_id=request.request_id, reason=reason)
            return ValidationResult(
                request_id=request.request_id,
                finding_id=request.finding_id,
                status=ValidationStatus.POLICY_REJECTED,
                method=request.strategy,
                observations=[ValidationObservation(
                    observation_type="POLICY",
                    summary="Execution rejected by policy engine.",
                    observed_behavior=reason,
                    confidence=1.0
                )],
                started_at=started_at,
                completed_at=datetime.datetime.now(datetime.UTC),
                duration_seconds=time.perf_counter() - start_time
            )

        # 2. Execute in Sandbox
        logger.info("VALIDATION_STARTED", request_id=request.request_id, target=request.target_id)
        status = ValidationStatus.INCONCLUSIVE
        observations = []
        
        try:
            await self.sandbox.create()
            logger.debug("SANDBOX_CREATED", request_id=request.request_id)
            
            observations = await self.sandbox.execute_validation(request)
            
            # 3. Determine result strictly from observations (System determines truth, not LLM)
            if any(obs.confidence >= 0.8 for obs in observations):
                status = ValidationStatus.CONFIRMED
            elif len(observations) > 0:
                status = ValidationStatus.REJECTED
                
            logger.info("VALIDATION_COMPLETED", request_id=request.request_id, status=status.value)
            
        except Exception as e:
            status = ValidationStatus.EXECUTION_ERROR
            logger.exception("VALIDATION_FAILED", request_id=request.request_id, error=str(e))
        finally:
            await self.sandbox.destroy()

        duration = time.perf_counter() - start_time
        completed_at = datetime.datetime.now(datetime.UTC)
        
        result = ValidationResult(
            request_id=request.request_id,
            finding_id=request.finding_id,
            status=status,
            method=request.strategy,
            observations=observations,
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration
        )

        # 4. Generate Evidence and store it
        finding = await self.evidence_repo.get(request.finding_id)
        if finding:
            evidence = FindingEvidence(
                source="Validator",
                evidence_type=EvidenceType.RUNTIME_OBSERVATION,
                summary=f"Validation {status.value} via {request.strategy}",
                normalized_evidence={"observations": [obs.model_dump(mode="json") for obs in observations]}
            )
            finding.add_evidence(evidence)
            await self.evidence_repo.store(finding)
            result.evidence_ids.append(evidence.evidence_id)
            logger.info("VALIDATION_EVIDENCE_CREATED", finding_id=finding.identity.finding_id)

        return result
