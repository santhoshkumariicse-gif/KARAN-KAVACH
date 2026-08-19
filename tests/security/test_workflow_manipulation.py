import pytest
from core.orchestrator.models import SecurityJob, JobState
from core.orchestrator.events import EventStore
from core.orchestrator.engine import OrchestratorEngine
from core.orchestrator.state_machine import StateMachine

def test_illegal_state_transition_is_blocked():
    event_store = EventStore()
    engine = OrchestratorEngine(event_store)
    
    job = engine.create_job(target_id="test-repo")
    
    # Valid transition
    engine.transition(job, JobState.QUEUED)
    assert job.status == JobState.QUEUED
    
    # Invalid transition (Workflow manipulation attempt: jumping straight to verified)
    with pytest.raises(ValueError, match="Invalid state transition"):
        engine.transition(job, JobState.VERIFYING)
        
    # Job status remains untouched
    assert job.status == JobState.QUEUED

def test_event_immutability():
    event_store = EventStore()
    engine = OrchestratorEngine(event_store)
    
    job = engine.create_job(target_id="test-repo")
    engine.transition(job, JobState.QUEUED)
    engine.transition(job, JobState.SCANNING)
    
    events = event_store.get_events_for_job(job.job_id)
    
    # Ensure all events were captured in order
    types = [e.event_type for e in events]
    assert types == ["JOB_CREATED", "STATE_CHANGED", "STATE_CHANGED"]
    
    # State transitions reflect accurately
    assert events[1].payload["to"] == "QUEUED"
    assert events[2].payload["to"] == "SCANNING"
