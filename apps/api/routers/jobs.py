import asyncio
from typing import Any
from fastapi import APIRouter, HTTPException, BackgroundTasks, Request
from fastapi.responses import EventSourceResponse
from pydantic import BaseModel

from core.orchestrator.engine import OrchestratorEngine
from core.orchestrator.events import EventStore
from core.orchestrator.models import SecurityJob, JobEvent

router = APIRouter(tags=["Jobs"])

event_store = EventStore()
orchestrator = OrchestratorEngine(event_store)


class CreateJobRequest(BaseModel):
    target_id: str


@router.post("", response_model=SecurityJob)
async def create_job(req: CreateJobRequest, background_tasks: BackgroundTasks):
    """Create a new security job and start it asynchronously."""
    job = orchestrator.create_job(req.target_id)
    background_tasks.add_task(orchestrator.execute_job, job.job_id)
    return job


@router.get("", response_model=list[SecurityJob])
async def list_jobs():
    """List all active security jobs."""
    return list(orchestrator.jobs.values())


@router.get("/{job_id}", response_model=SecurityJob)
async def get_job(job_id: str):
    """Get a specific security job."""
    if job_id not in orchestrator.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return orchestrator.jobs[job_id]


@router.get("/{job_id}/events", response_model=list[JobEvent])
async def get_job_events(job_id: str):
    """Get the immutable event timeline for a job."""
    if job_id not in orchestrator.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return orchestrator.event_store.get_events_for_job(job_id)


@router.get("/{job_id}/stream")
async def stream_job_events(job_id: str, request: Request):
    """SSE endpoint for real-time dashboard updates."""
    if job_id not in orchestrator.jobs:
        raise HTTPException(status_code=404, detail="Job not found")
        
    async def event_generator():
        last_index = 0
        while True:
            # If client disconnects
            if await request.is_disconnected():
                break
                
            events = orchestrator.event_store.get_events_for_job(job_id)
            if len(events) > last_index:
                for i in range(last_index, len(events)):
                    yield {"event": events[i].event_type, "data": events[i].model_dump_json()}
                last_index = len(events)
                
            job = orchestrator.jobs[job_id]
            if job.status in ["COMPLETED", "FAILED", "CANCELLED"]:
                # Send one final update then close
                yield {"event": "CLOSE", "data": '{"message": "Stream closed"}'}
                break
                
            await asyncio.sleep(0.5)

    return EventSourceResponse(event_generator())
