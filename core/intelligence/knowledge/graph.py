from typing import Dict, List
from core.intelligence.knowledge.entities import KnowledgeEntity, EntityType

class CyberKnowledgeGraph:
    """In-memory directed graph of cyber intelligence entities and relationships."""
    
    def __init__(self):
        self.entities: Dict[str, KnowledgeEntity] = {}
        # edges[from_id][relation] = list[to_id]
        self.edges: Dict[str, Dict[str, List[str]]] = {}
        # reverse edges for quick lookups
        self.reverse_edges: Dict[str, Dict[str, List[str]]] = {}

    def add_entity(self, entity: KnowledgeEntity):
        self.entities[entity.entity_id] = entity
        if entity.entity_id not in self.edges:
            self.edges[entity.entity_id] = {}
        if entity.entity_id not in self.reverse_edges:
            self.reverse_edges[entity.entity_id] = {}

    def add_relationship(self, from_id: str, relation: str, to_id: str):
        if from_id not in self.entities or to_id not in self.entities:
            raise ValueError("Entities must exist before adding relationships")
            
        if relation not in self.edges[from_id]:
            self.edges[from_id][relation] = []
        self.edges[from_id][relation].append(to_id)
        
        if relation not in self.reverse_edges[to_id]:
            self.reverse_edges[to_id][relation] = []
        self.reverse_edges[to_id][relation].append(from_id)

class RiskPropagator:
    """Calculates risk propagation across the knowledge graph."""
    
    @staticmethod
    def calculate_cascading_risk(graph: CyberKnowledgeGraph, finding_id: str) -> float:
        if finding_id not in graph.entities:
            return 0.0
            
        score = 1.0
        
        # Traverse "affects" -> "belongs_to" -> "exposes"
        if "affects" in graph.edges[finding_id]:
            for comp_id in graph.edges[finding_id]["affects"]:
                score += 2.0 # Impact on component
                if "belongs_to" in graph.edges[comp_id]:
                    for svc_id in graph.edges[comp_id]["belongs_to"]:
                        score += 5.0 # Impact on service
                        if "exposes" in graph.edges.get(svc_id, {}):
                            score += 10.0 # Service is exposed to an endpoint!
                            
        return score
