import datetime
from typing import Protocol

from core.evidence.models import SecurityFinding


class EvidenceRepository(Protocol):
    """Abstraction for evidence storage."""

    async def store(self, finding: SecurityFinding) -> None:
        ...

    async def get(self, finding_id: str) -> SecurityFinding | None:
        ...

    async def list(self) -> list[SecurityFinding]:
        ...

    async def delete(self, finding_id: str) -> bool:
        ...


class InMemoryEvidenceRepository:
    """In-memory implementation of EvidenceRepository for Phase 0-3."""

    def __init__(self) -> None:
        self._store: dict[str, SecurityFinding] = {}

    async def store(self, finding: SecurityFinding) -> None:
        # Update timestamp on save
        finding.identity.updated_at = datetime.datetime.now(datetime.UTC)
        self._store[finding.identity.finding_id] = finding

    async def get(self, finding_id: str) -> SecurityFinding | None:
        return self._store.get(finding_id)

    async def list(self) -> list[SecurityFinding]:
        return list(self._store.values())

    async def delete(self, finding_id: str) -> bool:
        if finding_id in self._store:
            del self._store[finding_id]
            return True
        return False
