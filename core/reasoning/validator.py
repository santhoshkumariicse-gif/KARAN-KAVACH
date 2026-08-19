from tools.enums import ScannerType
from core.reasoning.models import ReasoningDecision


class ReasoningDecisionValidator:
    """Validates the structure and policy adherence of AI decisions."""

    ALLOWED_VALIDATION_STRATEGIES = {
        "STATIC_REPRODUCTION",
        "LOCAL_HTTP_TEST",
        "AUTHORIZED_DAST",
        "CONTROLLED_FUZZ",
        "DEPENDENCY_CONFIRMATION",
        "CONFIGURATION_CHECK",
    }

    ALLOWED_TOOLS = {t.value for t in ScannerType}

    def validate(self, decision: ReasoningDecision) -> tuple[bool, str | None]:
        """
        Validate the decision against system policies.
        Returns (is_valid, error_reason).
        """
        if decision.confidence < 0.0 or decision.confidence > 1.0:
            return False, "Confidence score out of range [0.0, 1.0]"

        if decision.validation_required:
            if not decision.validation_strategy:
                return False, "validation_strategy required when validation_required is True"
                
            if decision.validation_strategy not in self.ALLOWED_VALIDATION_STRATEGIES:
                return False, f"Unauthorized validation strategy: {decision.validation_strategy}"

            for tool in decision.recommended_tools:
                if tool not in self.ALLOWED_TOOLS:
                    return False, f"Unauthorized tool recommendation: {tool}"

        return True, None
