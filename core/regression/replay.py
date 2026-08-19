import time
import structlog
from typing import Any

from core.regression.models import ReplayResult, ReplayStatus
from core.validation.executor import ValidationExecutor
from core.validation.models import ValidationRequest

logger = structlog.get_logger(__name__)


class AttackReplayer:
    """Replays the original validation scenario against the patched environment."""

    def __init__(self, validation_executor: ValidationExecutor):
        self.validation_executor = validation_executor

    async def replay(self, original_request: ValidationRequest) -> ReplayResult:
        """
        Executes the exact same validation request that originally proved the vulnerability.
        The expectation is that the attack is now BLOCKED.
        """
        start_time = time.perf_counter()
        logger.info("ATTACK_REPLAY_STARTED", request_id=original_request.request_id)

        try:
            # We use the existing validation engine to replay the scenario.
            # In a real environment, this would target the isolated git worktree rather than the original target_id.
            # For this phase architecture, we simulate the result.
            
            result = await self.validation_executor.execute(original_request)
            
            # The validation engine returns CONFIRMED if it successfully exploits.
            # Therefore, if the patch works, the validation engine should return REJECTED (attack failed).
            status = ReplayStatus.ERROR
            observed = f"Validation returned {result.status.value}"
            
            if result.status.value == "REJECTED":
                status = ReplayStatus.BLOCKED
                observed = "Vulnerability exploit attempt failed (Blocked)."
            elif result.status.value == "CONFIRMED":
                status = ReplayStatus.STILL_VULNERABLE
                observed = "Vulnerability exploit attempt succeeded (Still Vulnerable)."
            else:
                status = ReplayStatus.INCONCLUSIVE
                
            logger.info("ATTACK_REPLAY_COMPLETED", status=status.value)
            
            return ReplayResult(
                expected_behavior="Exploit attempt is rejected or times out safely.",
                observed_behavior=observed,
                status=status,
                duration_seconds=time.perf_counter() - start_time
            )
            
        except Exception as e:
            logger.exception("ATTACK_REPLAY_FAILED", error=str(e))
            return ReplayResult(
                expected_behavior="Exploit attempt is rejected or times out safely.",
                observed_behavior=f"Error during replay: {e}",
                status=ReplayStatus.ERROR,
                duration_seconds=time.perf_counter() - start_time
            )
