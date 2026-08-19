from core.evidence.enums import FindingStatus
from core.evidence.models import SecurityFinding


class InvalidStateTransitionError(ValueError):
    """Raised when an invalid state transition is attempted."""
    pass


class FindingStateMachine:
    """Manages the state transitions for a SecurityFinding."""

    # Valid transitions from -> list[to]
    VALID_TRANSITIONS: dict[FindingStatus, list[FindingStatus]] = {
        FindingStatus.DISCOVERED: [FindingStatus.TRIAGED, FindingStatus.REJECTED],
        FindingStatus.TRIAGED: [FindingStatus.HYPOTHESIS_CREATED, FindingStatus.REJECTED],
        FindingStatus.HYPOTHESIS_CREATED: [FindingStatus.VALIDATING, FindingStatus.REJECTED],
        FindingStatus.VALIDATING: [FindingStatus.CONFIRMED, FindingStatus.REJECTED],
        FindingStatus.CONFIRMED: [FindingStatus.PATCHING],
        FindingStatus.PATCHING: [FindingStatus.PATCH_TESTING, FindingStatus.FAILED],
        FindingStatus.PATCH_TESTING: [FindingStatus.REGRESSION, FindingStatus.FAILED],
        FindingStatus.REGRESSION: [FindingStatus.VERIFIED, FindingStatus.FAILED],
        # Terminal states have no outbound transitions
        FindingStatus.REJECTED: [],
        FindingStatus.VERIFIED: [],
        FindingStatus.FAILED: [],
    }

    @classmethod
    def transition_to(cls, finding: SecurityFinding, new_status: FindingStatus) -> None:
        """
        Transition a finding to a new status.
        
        Args:
            finding: The finding to update.
            new_status: The target status.
            
        Raises:
            InvalidStateTransitionError: If the transition is not allowed.
        """
        current_status = finding.status

        # Identity transition is generally fine
        if current_status == new_status:
            return

        allowed_next_states = cls.VALID_TRANSITIONS.get(current_status, [])
        if new_status not in allowed_next_states:
            raise InvalidStateTransitionError(
                f"Cannot transition finding from {current_status.value} to {new_status.value}"
            )

        finding.status = new_status
