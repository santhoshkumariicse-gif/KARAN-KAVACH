import pytest

from core.evidence.enums import FindingStatus
from core.evidence.models import SecurityFinding
from core.evidence.state_machine import FindingStateMachine, InvalidStateTransitionError


def test_valid_state_transition(sample_finding: SecurityFinding):
    # Initial state should be DISCOVERED
    assert sample_finding.status == FindingStatus.DISCOVERED
    
    # Valid transition to TRIAGED
    FindingStateMachine.transition_to(sample_finding, FindingStatus.TRIAGED)
    assert sample_finding.status == FindingStatus.TRIAGED


def test_invalid_state_transition(sample_finding: SecurityFinding):
    # DISCOVERED to CONFIRMED is invalid
    with pytest.raises(InvalidStateTransitionError):
        FindingStateMachine.transition_to(sample_finding, FindingStatus.CONFIRMED)
        
    assert sample_finding.status == FindingStatus.DISCOVERED


def test_identity_transition(sample_finding: SecurityFinding):
    # DISCOVERED to DISCOVERED shouldn't raise
    FindingStateMachine.transition_to(sample_finding, FindingStatus.DISCOVERED)
    assert sample_finding.status == FindingStatus.DISCOVERED


def test_terminal_state(sample_finding: SecurityFinding):
    sample_finding.status = FindingStatus.REJECTED
    
    with pytest.raises(InvalidStateTransitionError):
        FindingStateMachine.transition_to(sample_finding, FindingStatus.DISCOVERED)
