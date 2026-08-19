from fastapi import APIRouter, HTTPException

from core.evidence.correlation import EvidenceCorrelator
from core.evidence.graph import EvidenceGraph
from core.evidence.repository import InMemoryEvidenceRepository
from core.reasoning.engine import ReasoningEngine
from core.reasoning.models import ReasoningAudit, ReasoningDecision
from core.reasoning.provider import MockLLMProvider

router = APIRouter(tags=["Reasoning"])

# Dependency Injection placeholders
evidence_repo = InMemoryEvidenceRepository()
graph = EvidenceGraph(evidence_repo, EvidenceCorrelator())

# For Phase 4/5 we initialize with MockLLMProvider by default
reasoning_engine = ReasoningEngine(
    provider=MockLLMProvider(),
    prompt_path="configs/prompts/reasoner/v1.txt"
)


@router.post("/analyze/{finding_id}", response_model=ReasoningDecision)
async def analyze_finding(finding_id: str) -> ReasoningDecision:
    """Analyze a specific finding and generate a structured decision."""
    finding = await evidence_repo.get(finding_id)
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")

    relationships = await graph.get_relationships_for_finding(finding_id)
    decision, audit = await reasoning_engine.analyze(finding, relationships)

    if not decision:
        raise HTTPException(status_code=422, detail=f"Reasoning failed: {audit.error}")

    return decision


@router.get("/{reasoning_id}", response_model=ReasoningAudit)
async def get_reasoning_audit(reasoning_id: str):
    """Get the audit log for a specific reasoning execution."""
    # In a real app this would fetch from a database.
    # We return a 501 for now as we don't have an audit repository implemented in Phase 4 yet.
    raise HTTPException(status_code=501, detail="Audit retrieval not implemented in memory store")
