import asyncio
import structlog
from typing import Any

from core.orchestrator.events import EventStore
from core.orchestrator.models import SecurityJob, JobState
from core.orchestrator.state_machine import StateMachine

# We import the core engines to orchestrate them
from core.remediation.engine import RemediationEngine
from core.regression.engine import RegressionEngine
from core.assurance.engine import AssuranceEngine
from core.reasoning.engine import ReasoningEngine
from core.validation.executor import ValidationExecutor
from core.validation.planner import ValidationPlanner

logger = structlog.get_logger(__name__)

class OrchestratorEngine:
    """The brain of the KARAN-KAVACH platform, coordinating all phases."""

    def __init__(
        self, 
        event_store: EventStore,
        # In a real app we'd inject these, but for simplicity of this E2E we'll assume they exist or are mocked
        reasoning_engine: Any = None,
        validation_planner: Any = None,
        validation_executor: Any = None,
        patch_engine: Any = None,
        regression_engine: Any = None,
        proof_engine: Any = None
    ):
        self.event_store = event_store
        
        self.reasoning = reasoning_engine
        self.planner = validation_planner
        self.executor = validation_executor
        self.patcher = patch_engine
        self.regression = regression_engine
        self.prover = proof_engine
        
        self.jobs: dict[str, SecurityJob] = {}

    def create_job(self, target_id: str) -> SecurityJob:
        job = SecurityJob(target_id=target_id)
        self.jobs[job.job_id] = job
        self.event_store.append(job.job_id, "JOB_CREATED", {"target_id": target_id})
        return job

    def transition(self, job: SecurityJob, next_state: JobState, payload: dict[str, Any] | None = None) -> None:
        StateMachine.validate_transition(job.status, next_state)
        old_state = job.status
        job.status = next_state
        self.event_store.append(job.job_id, f"STATE_CHANGED", {
            "from": old_state.value, 
            "to": next_state.value,
            **(payload or {})
        })
        logger.info("Job transitioned", job_id=job.job_id, state=next_state.value)

    async def execute_job(self, job_id: str):
        """Main execution loop for a job."""
        job = self.jobs.get(job_id)
        if not job:
            logger.error("Job not found", job_id=job_id)
            return

        try:
            self.transition(job, JobState.QUEUED)
            await asyncio.sleep(0.1)
            self.transition(job, JobState.SCANNING)
            await asyncio.sleep(0.5) # Simulate scanning
            
            # Simulate finding discovered
            job.findings.append("mock-finding-1")
            self.event_store.append(job.job_id, "FINDING_CREATED", {"finding_id": "mock-finding-1"})
            job.active_finding_id = "mock-finding-1"
            
            self.transition(job, JobState.REASONING)
            await asyncio.sleep(0.5) # Simulate reasoning
            
            self.transition(job, JobState.VALIDATING)
            await asyncio.sleep(0.5) # Simulate validation
            
            self.transition(job, JobState.CONFIRMED)
            
            self.transition(job, JobState.PATCHING)
            await asyncio.sleep(0.5) # Simulate patch creation
            job.active_patch_id = "mock-patch-1"
            
            self.transition(job, JobState.REGRESSION)
            await asyncio.sleep(0.5) # Simulate build/tests
            
            self.transition(job, JobState.REPLAYING)
            await asyncio.sleep(0.5) # Simulate attack replay
            
            self.transition(job, JobState.VERIFYING)
            await asyncio.sleep(0.5) # Simulate proof evaluation
            
            self.transition(job, JobState.COMPLETED)
            
        except Exception as e:
            logger.exception("Job failed", job_id=job_id)
            self.transition(job, JobState.FAILED, {"error": str(e)})
