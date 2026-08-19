from fastapi import APIRouter, HTTPException

from core.evidence.correlation import EvidenceCorrelator
from core.evidence.graph import EvidenceGraph
from core.evidence.models import SecurityFinding
from core.evidence.relationships import EvidenceRelationship
from core.evidence.repository import InMemoryEvidenceRepository

router = APIRouter(tags=["Evidence"])

# Dependency Injection Placeholder: In a real app this would be injected via FastAPI Depends
evidence_repo = InMemoryEvidenceRepository()
correlator = EvidenceCorrelator()
graph = EvidenceGraph(repository=evidence_repo, correlator=correlator)


@router.get("/findings")
async def list_findings() -> list[SecurityFinding]:
    """List all findings."""
    return await evidence_repo.list()


@router.get("/findings/{finding_id}")
async def get_finding(finding_id: str) -> SecurityFinding:
    """Get a specific finding by ID."""
    finding = await evidence_repo.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return finding


@router.get("/findings/{finding_id}/relationships")
async def get_finding_relationships(finding_id: str) -> list[EvidenceRelationship]:
    """Get relationships for a specific finding."""
    # Verify finding exists first
    finding = await evidence_repo.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return await graph.get_relationships_for_finding(finding_id)


@router.get("/evidence/{evidence_id}")
async def get_evidence(evidence_id: str) -> dict:
    """Get specific evidence by ID (across all findings)."""
    findings = await evidence_repo.list()
    for finding in findings:
        for ev in finding.evidence:
            if ev.evidence_id == evidence_id:
                return {"finding_id": finding.identity.finding_id, "evidence": ev.model_dump(mode="json")}
    raise HTTPException(status_code=404, detail="Evidence not found")
