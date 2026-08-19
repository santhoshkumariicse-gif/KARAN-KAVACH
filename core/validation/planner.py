import uuid
from typing import Any

from core.reasoning.models import ReasoningDecision
from core.validation.models import ValidationRequest, ResourcePolicy


class ValidationPlanner:
    """Converts a ReasoningDecision into a controlled ValidationRequest."""

    def create_plan(
        self,
        decision: ReasoningDecision,
        target_id: str,
        authorization_context: dict[str, Any]
    ) -> ValidationRequest | None:
        """
        Create a validation request from an AI decision.
        Returns None if no validation is requested or if the strategy is missing.
        """
        if not decision.validation_required or not decision.validation_strategy:
            return None

        # Pick the first recommended tool, or default to a generic executor tool
        tool = decision.recommended_tools[0] if decision.recommended_tools else "DAST"

        return ValidationRequest(
            request_id=str(uuid.uuid4()),
            finding_id=decision.finding_id,
            target_id=target_id,
            strategy=decision.validation_strategy,
            tool=tool,
            authorization_context=authorization_context,
            # Assign conservative defaults, the Policy Engine will enforce maximums
            resource_policy=ResourcePolicy(
                max_memory_mb=256,
                timeout_seconds=30,
                network_restricted=True
            )
        )
