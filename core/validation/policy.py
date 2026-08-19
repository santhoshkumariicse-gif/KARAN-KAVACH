from core.reasoning.validator import ReasoningDecisionValidator
from core.validation.models import ValidationRequest


class PolicyEngine:
    """Enforces authorization and resource limits before validation executes."""

    def __init__(self) -> None:
        # Predefined allowed targets for the competition environment
        self.allowed_targets = {"localhost", "127.0.0.1", "sandbox.local"}

    def is_target_authorized(self, target_id: str) -> bool:
        """Check if the target is explicitly in the allowlist."""
        # Note: A real implementation would parse the target_id properly if it's a URL or IP
        for allowed in self.allowed_targets:
            if allowed in target_id.lower():
                return True
        return False

    def check_policy(self, request: ValidationRequest) -> tuple[bool, str | None]:
        """
        Evaluate a validation request against security policies.
        Returns (is_allowed, rejection_reason).
        """
        if not self.is_target_authorized(request.target_id):
            return False, f"Target '{request.target_id}' is not authorized."

        if request.strategy not in ReasoningDecisionValidator.ALLOWED_VALIDATION_STRATEGIES:
            return False, f"Strategy '{request.strategy}' is not authorized."

        if request.tool not in ReasoningDecisionValidator.ALLOWED_TOOLS:
            return False, f"Tool '{request.tool}' is not authorized."

        # Enforce conservative resource limits overriding request if necessary
        if request.resource_policy.timeout_seconds > 300:
            return False, "Requested timeout exceeds global maximum (300s)."
            
        if request.resource_policy.max_memory_mb > 2048:
            return False, "Requested memory exceeds global maximum (2048MB)."

        return True, None
