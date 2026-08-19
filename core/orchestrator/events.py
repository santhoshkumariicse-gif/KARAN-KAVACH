import structlog
from typing import Any
from core.orchestrator.models import JobEvent

logger = structlog.get_logger(__name__)


class EventStore:
    """An immutable event log for job tracking."""
    
    def __init__(self):
        # In-memory store for demonstration
        self._events: list[JobEvent] = []
        
    def append(self, job_id: str, event_type: str, payload: dict[str, Any] | None = None) -> JobEvent:
        """Append a new immutable event to the store."""
        event = JobEvent(
            job_id=job_id,
            event_type=event_type,
            payload=payload or {}
        )
        self._events.append(event)
        
        # We also log it for observability
        logger.info(f"EVENT: {event_type}", job_id=job_id, event_id=event.event_id)
        
        return event
        
    def get_events_for_job(self, job_id: str) -> list[JobEvent]:
        """Retrieve the event timeline for a job."""
        return [e for e in self._events if e.job_id == job_id]
