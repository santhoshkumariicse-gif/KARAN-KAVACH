import pytest
from core.orchestrator.models import JobState
from core.orchestrator.state_machine import StateMachine

def test_valid_state_transition():
    # SCANNING -> ANALYZING is valid
    assert StateMachine.can_transition(JobState.SCANNING, JobState.ANALYZING) is True
    # Test does not raise
    StateMachine.validate_transition(JobState.SCANNING, JobState.ANALYZING)

def test_invalid_state_transition():
    # SCANNING -> VERIFYING is invalid
    assert StateMachine.can_transition(JobState.SCANNING, JobState.VERIFYING) is False
    
    with pytest.raises(ValueError, match="Invalid state transition"):
        StateMachine.validate_transition(JobState.SCANNING, JobState.VERIFYING)
        
def test_idempotent_transition():
    # Self transitions are valid
    assert StateMachine.can_transition(JobState.REASONING, JobState.REASONING) is True
