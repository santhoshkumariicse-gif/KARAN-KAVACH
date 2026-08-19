import structlog

from core.evidence.enums import FindingStatus
from core.evidence.models import SecurityFinding
from core.remediation.models import RemediationArtifact, RemediationStatus
from core.regression.models import ProofArtifact, RegressionResult, ReplayStatus, VerificationStatus
from core.validation.models import ValidationRequest

logger = structlog.get_logger(__name__)


class AssuranceEngine:
    """Deterministically verifies if a fix is valid."""

    def evaluate(
        self,
        finding: SecurityFinding,
        patch: RemediationArtifact,
        regression_result: RegressionResult,
        original_validation: ValidationRequest | None = None
    ) -> ProofArtifact:
        """
        Calculates the final verification status based strictly on deterministic rules,
        not LLM opinions.
        """
        logger.info("PROOF_EVALUATION_STARTED", finding_id=finding.identity.finding_id, patch_id=patch.patch_id)
        
        status = VerificationStatus.UNVERIFIED
        reasons = []

        # Rule 1: Original Vulnerability must have been confirmed
        if finding.status != FindingStatus.CONFIRMED:
            reasons.append("Finding was never CONFIRMED by validation.")
            status = VerificationStatus.FAILED

        # Rule 2: Patch must be applied
        elif patch.status != RemediationStatus.APPLIED:
            reasons.append(f"Patch status is {patch.status.value}, not APPLIED.")
            status = VerificationStatus.FAILED

        # Rule 3: Tests must pass
        elif regression_result.tests_failed > 0:
            reasons.append(f"Regression suite had {regression_result.tests_failed} failures.")
            status = VerificationStatus.FAILED
            
        # Rule 4: Attack Replay must be BLOCKED
        elif regression_result.replay_result:
            if regression_result.replay_result.status == ReplayStatus.BLOCKED:
                reasons.append("Attack replay successfully BLOCKED.")
                status = VerificationStatus.VERIFIED
            elif regression_result.replay_result.status == ReplayStatus.STILL_VULNERABLE:
                reasons.append("Attack replay was STILL_VULNERABLE.")
                status = VerificationStatus.FAILED
            else:
                reasons.append(f"Attack replay was {regression_result.replay_result.status.value}.")
                status = VerificationStatus.INCONCLUSIVE
        elif original_validation:
             # We had an original validation but it wasn't replayed?
             reasons.append("Missing replay result for the original validation.")
             status = VerificationStatus.INCONCLUSIVE
        else:
            # If there was no original validation, we can't fully verify the fix dynamically.
            # We must rely on static verification (Partially Verified).
            reasons.append("No dynamic validation replay available. Relying on static test passes.")
            status = VerificationStatus.PARTIALLY_VERIFIED

        logger.info("PROOF_GENERATED", finding_id=finding.identity.finding_id, status=status.value)
        
        return ProofArtifact(
            finding_id=finding.identity.finding_id,
            patch_id=patch.patch_id,
            verification_status=status,
            evidence=[{"reason": r} for r in reasons],
            replay=regression_result.replay_result.model_dump(mode="json") if regression_result.replay_result else {},
            tests={
                "run": regression_result.tests_run,
                "passed": regression_result.tests_passed,
                "failed": regression_result.tests_failed
            }
        )
