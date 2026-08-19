import json
from pathlib import Path
from core.intelligence.knowledge.entities import KnowledgeEntity, EntityType, Provenance, ConfidenceScore
from core.intelligence.knowledge.graph import CyberKnowledgeGraph

class LocalIntelligenceImporter:
    """Imports offline vulnerability intelligence securely."""
    
    def __init__(self, graph: CyberKnowledgeGraph):
        self.graph = graph

    def import_cve_bundle(self, bundle_path: str):
        """Imports a JSON bundle of CVEs without overwriting authoritative evidence."""
        path = Path(bundle_path)
        if not path.exists():
            return
            
        with open(path, "r") as f:
            data = json.load(f)
            
        for cve_record in data.get("cves", []):
            prov = Provenance(
                source="NVD_LOCAL_BUNDLE",
                version="1.0",
                confidence=ConfidenceScore.TRUSTED,
                collector="OfflineBundleImporter"
            )
            entity = KnowledgeEntity(
                entity_id=cve_record["id"],
                entity_type=EntityType.VULNERABILITY,
                provenance=prov,
                properties={"severity": cve_record.get("cvss", 0.0)}
            )
            self.graph.add_entity(entity)
