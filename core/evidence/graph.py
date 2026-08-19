from enum import Enum
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from core.evidence.relationships import EvidenceRelationship

class ConfidenceLevel(str, Enum):
    CONFIRMED = "CONFIRMED"
    LIKELY = "LIKELY"
    POSSIBLE = "POSSIBLE"
    INCONCLUSIVE = "INCONCLUSIVE"
    DISPROVEN = "DISPROVEN"

class EvidenceNode(BaseModel):
    node_id: str
    source_tool: str
    description: str
    raw_data: Any = None

class EvidenceGraph:
    """Combines original Phase 3 graph API with Phase 14 confidence model."""
    
    def __init__(self, repository: Any = None, correlator: Any = None) -> None:
        self.repository = repository
        self.correlator = correlator
        self.nodes: Dict[str, EvidenceNode] = {}
        self.edges: List[tuple[str, str]] = []
        self.relationships: List[EvidenceRelationship] = []

    def add_node(self, node: EvidenceNode) -> None:
        self.nodes[node.node_id] = node

    def add_edge(self, from_id: str, to_id: str) -> None:
        if from_id in self.nodes and to_id in self.nodes:
            self.edges.append((from_id, to_id))

    def get_confidence_score(self) -> ConfidenceLevel:
        if not self.nodes:
            return ConfidenceLevel.INCONCLUSIVE
        
        tool_counts = {node.source_tool for node in self.nodes.values()}
        
        if "SANDBOX_DYNAMIC" in tool_counts:
            return ConfidenceLevel.CONFIRMED
        if "SAST" in tool_counts and "SCA" in tool_counts:
            return ConfidenceLevel.LIKELY
        if "SAST" in tool_counts:
            return ConfidenceLevel.POSSIBLE
            
        return ConfidenceLevel.INCONCLUSIVE

    async def add_finding(self, finding: Any) -> None:
        if not self.repository or not self.correlator:
            return
            
        existing_findings = await self.repository.list()
        new_rels = self.correlator.correlate(finding, existing_findings)
        
        is_duplicate = False
        for rel in new_rels:
            self.relationships.append(rel)
            # Both relationship_type are technically an Enum, but could be str.
            if getattr(rel.relationship_type, "value", rel.relationship_type) in ("DUPLICATE_OF", "CORROBORATES"):
                is_duplicate = True
                target = await self.repository.get(rel.target_finding_id)
                if target:
                    for ev in finding.evidence:
                        target.add_evidence(ev)
                    await self.repository.store(target)
                    
        if not is_duplicate:
            await self.repository.store(finding)
        
    async def get_relationships_for_finding(self, finding_id: str) -> list[EvidenceRelationship]:
        """Backward compatibility for Phase 3 Reasoning API."""
        return [
            rel for rel in self.relationships 
            if rel.source_finding_id == finding_id or rel.target_finding_id == finding_id
        ]
