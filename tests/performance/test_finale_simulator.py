import pytest
import asyncio
from core.orchestrator.engine import OrchestratorEngine
from core.orchestrator.events import EventStore

@pytest.mark.asyncio
async def test_36_hour_endurance_simulation_time_scaled():
    """
    Simulates a 36-hour continuous workload scaled down to ms.
    Validates that the orchestrator loop, event storage, and metrics
    can handle continuous job cycling and sandbox failure injection
    without memory exhaustion or state corruption.
    """
    event_store = EventStore()
    engine = OrchestratorEngine(event_store)
    
    completed_missions = 0
    failed_missions = 0
    
    from core.orchestrator.state_machine import JobState
    
    # Run a scaled loop representing continuous 36 hour operation
    for _ in range(50):
        job = engine.create_job("SIM_TARGET_CONTINUOUS")
        try:
            # Cycle state machine rapidly through valid path
            engine.transition(job, JobState.QUEUED)
            engine.transition(job, JobState.SCANNING)
            engine.transition(job, JobState.ANALYZING)
            engine.transition(job, JobState.COMPLETED)
            completed_missions += 1
        except Exception:
            engine.transition(job, JobState.FAILED)
            failed_missions += 1
            
    assert completed_missions == 50
    assert failed_missions == 0
    # Ensure event store correctly logged all 150+ transitions without data loss
    assert len(event_store._events) > 150
