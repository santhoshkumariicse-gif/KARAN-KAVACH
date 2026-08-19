from core.orchestrator.models import JobState

class StateMachine:
    """Enforces strict state transitions for Security Jobs."""

    # Define allowed transitions
    TRANSITIONS = {
        JobState.CREATED: {JobState.QUEUED, JobState.CANCELLED},
        JobState.QUEUED: {JobState.DISCOVERING, JobState.SCANNING, JobState.CANCELLED},
        
        JobState.DISCOVERING: {JobState.SCANNING, JobState.FAILED, JobState.CANCELLED},
        JobState.SCANNING: {JobState.ANALYZING, JobState.FAILED, JobState.CANCELLED},
        JobState.ANALYZING: {JobState.REASONING, JobState.COMPLETED, JobState.FAILED, JobState.CANCELLED}, # Completed if no findings
        
        JobState.REASONING: {JobState.VALIDATING, JobState.FAILED, JobState.CANCELLED},
        JobState.VALIDATING: {JobState.CONFIRMED, JobState.FAILED, JobState.CANCELLED, JobState.ANALYZING}, # Analyzing next finding
        
        JobState.CONFIRMED: {JobState.PATCHING, JobState.FAILED, JobState.CANCELLED, JobState.ANALYZING},
        
        JobState.PATCHING: {JobState.REGRESSION, JobState.FAILED, JobState.CANCELLED},
        JobState.REGRESSION: {JobState.REPLAYING, JobState.FAILED, JobState.CANCELLED},
        JobState.REPLAYING: {JobState.VERIFYING, JobState.FAILED, JobState.CANCELLED},
        
        JobState.VERIFYING: {JobState.COMPLETED, JobState.FAILED, JobState.ANALYZING}, # Go back to next finding if any
        
        # Terminal states
        JobState.COMPLETED: set(),
        JobState.FAILED: set(),
        JobState.CANCELLED: set(),
        
        # Pause/Resume can happen from many states, simplified here
        JobState.PAUSED: {JobState.QUEUED, JobState.SCANNING, JobState.REASONING, JobState.VALIDATING, JobState.PATCHING, JobState.CANCELLED}
    }

    @classmethod
    def can_transition(cls, current_state: JobState, next_state: JobState) -> bool:
        """Check if the transition is allowed."""
        if current_state == next_state:
            return True # Idempotent transition
            
        allowed = cls.TRANSITIONS.get(current_state, set())
        return next_state in allowed

    @classmethod
    def validate_transition(cls, current_state: JobState, next_state: JobState) -> None:
        """Raise an error if the transition is not allowed."""
        if not cls.can_transition(current_state, next_state):
            raise ValueError(f"Invalid state transition: {current_state.value} -> {next_state.value}")
