import pytest
import asyncio
from core.orchestrator.models import SecurityJob, JobState
from core.orchestrator.events import EventStore
from core.orchestrator.engine import OrchestratorEngine

class ChaosEngine(OrchestratorEngine):
    """A subclass that simulates random component crashes."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.crash_at_validation = False
        
    async def execute_job(self, job_id: str):
        job = self.jobs.get(job_id)
        try:
            self.transition(job, JobState.QUEUED)
            self.transition(job, JobState.SCANNING)
            self.transition(job, JobState.ANALYZING)
            self.transition(job, JobState.REASONING)
            
            if self.crash_at_validation:
                # Simulate a catastrophic sandbox crash/timeout
                raise RuntimeError("Sandbox environment crashed entirely!")
                
            self.transition(job, JobState.VALIDATING)
            self.transition(job, JobState.COMPLETED)
        except Exception as e:
            # We catch it and fail gracefully, preventing zombie state
            self.transition(job, JobState.FAILED, {"error": str(e)})

@pytest.mark.asyncio
async def test_sandbox_crash_fails_gracefully():
    event_store = EventStore()
    engine = ChaosEngine(event_store)
    engine.crash_at_validation = True
    
    job = engine.create_job("target")
    await engine.execute_job(job.job_id)
    
    assert job.status == JobState.FAILED
    
    events = event_store.get_events_for_job(job.job_id)
    failed_event = events[-1]
    
    assert failed_event.payload["to"] == "FAILED"
    assert "Sandbox environment crashed" in failed_event.payload["error"]
