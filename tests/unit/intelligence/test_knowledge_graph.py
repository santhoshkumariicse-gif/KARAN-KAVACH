import pytest
from core.intelligence.knowledge.entities import KnowledgeEntity, EntityType, Provenance, ConfidenceScore
from core.intelligence.knowledge.graph import CyberKnowledgeGraph, RiskPropagator

def test_cascading_risk_propagation():
    graph = CyberKnowledgeGraph()
    
    prov = Provenance(source="SYS", version="1.0", confidence=ConfidenceScore.VERIFIED, collector="SYS")
    
    f = KnowledgeEntity(entity_id="F-1", entity_type=EntityType.FINDING, provenance=prov)
    c = KnowledgeEntity(entity_id="C-1", entity_type=EntityType.COMPONENT, provenance=prov)
    s = KnowledgeEntity(entity_id="S-1", entity_type=EntityType.SERVICE, provenance=prov)
    e = KnowledgeEntity(entity_id="Endpoint-1", entity_type=EntityType.ASSET, provenance=prov)
    
    graph.add_entity(f)
    graph.add_entity(c)
    graph.add_entity(s)
    graph.add_entity(e)
    
    # Link: Finding -> affects -> Component -> belongs_to -> Service -> exposes -> Endpoint
    graph.add_relationship("F-1", "affects", "C-1")
    graph.add_relationship("C-1", "belongs_to", "S-1")
    graph.add_relationship("S-1", "exposes", "Endpoint-1") # Endpoint doesn't have to exist as entity for the reverse lookup check
    
    score = RiskPropagator.calculate_cascading_risk(graph, "F-1")
    # Base(1) + affects_component(2) + affects_service(5) + service_exposed(10) = 18
    assert score == 18.0
