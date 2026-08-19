import structlog

from core.evidence.enums import Severity
from core.evidence.models import SecurityFinding
from core.evidence.relationships import EvidenceRelationship, RelationshipType

logger = structlog.get_logger(__name__)


class EvidenceCorrelator:
    """Handles logic for correlating and deduplicating security findings."""

    def __init__(self) -> None:
        pass

    def calculate_confidence(self, finding: SecurityFinding, related_findings: list[SecurityFinding] = None) -> float:
        """
        Deterministic confidence calculation based on transparent signals.
        
        Factors:
        - Baseline confidence based on severity and source reliability.
        - Boosted by corroborating evidence from different scanners.
        """
        confidence = 0.5  # Base confidence

        # Factor 1: Evidence Completeness (e.g., has CWE, has location)
        if finding.classification.cwe:
            confidence += 0.1
        if finding.location.file and finding.location.line:
            confidence += 0.1
            
        # Factor 2: Severity weighting
        severity_weights = {
            Severity.CRITICAL: 0.15,
            Severity.HIGH: 0.1,
            Severity.MEDIUM: 0.05,
            Severity.LOW: 0.0,
            Severity.INFO: -0.1
        }
        confidence += severity_weights.get(finding.classification.severity, 0.0)

        # Factor 3: Corroboration (Cross-tool agreement)
        if related_findings:
            # Count distinct sources among related corroborating findings
            sources = {ev.source for f in related_findings for ev in f.evidence}
            # Also include the source of the finding itself
            sources.update({ev.source for ev in finding.evidence})
            
            if len(sources) > 1:
                # 0.1 boost for each additional tool corroborating the finding (cap at 0.3)
                boost = min(0.1 * (len(sources) - 1), 0.3)
                confidence += boost

        return min(max(confidence, 0.0), 1.0)

    def correlate(self, new_finding: SecurityFinding, existing_findings: list[SecurityFinding]) -> list[EvidenceRelationship]:
        """
        Identify relationships between a new finding and existing findings.
        Returns a list of relationships.
        """
        relationships = []
        
        for existing in existing_findings:
            # Check for EXACT duplicate based on deterministic fingerprint
            if new_finding.identity.fingerprint == existing.identity.fingerprint:
                # If they have different evidence sources, it corroborates
                new_sources = {ev.source for ev in new_finding.evidence}
                existing_sources = {ev.source for ev in existing.evidence}
                
                if new_sources.isdisjoint(existing_sources):
                    rel_type = RelationshipType.CORROBORATES
                    confidence = 0.9
                    reason = "Exact fingerprint match from different scanner sources."
                else:
                    rel_type = RelationshipType.DUPLICATE_OF
                    confidence = 1.0
                    reason = "Exact fingerprint match from the same scanner source."
                    
                relationships.append(EvidenceRelationship(
                    source_finding_id=new_finding.identity.finding_id,
                    target_finding_id=existing.identity.finding_id,
                    relationship_type=rel_type,
                    confidence=confidence,
                    reason=reason,
                ))
                continue

            # Check for SAME ROOT CAUSE (e.g. same vulnerability type in same file, nearby lines)
            if (new_finding.classification.vulnerability_type == existing.classification.vulnerability_type and 
                new_finding.location.file == existing.location.file):
                
                line_diff = abs((new_finding.location.line or 0) - (existing.location.line or 0))
                if line_diff <= 5: # Arbitrary proximity threshold
                    relationships.append(EvidenceRelationship(
                        source_finding_id=new_finding.identity.finding_id,
                        target_finding_id=existing.identity.finding_id,
                        relationship_type=RelationshipType.SAME_ROOT_CAUSE,
                        confidence=0.7,
                        reason=f"Same vulnerability type in close proximity (diff: {line_diff} lines).",
                    ))
                    continue
            
            # Check for CONFLICTS_WITH (This is a simplified example. Real conflicts are harder to detect deterministically)
            # E.g. Scanner A says vulnerable, Scanner B explicitly says safe.
            # In Phase 2/3 we mainly gather evidence. If two findings have the same fingerprint but radically different severity:
            if new_finding.identity.fingerprint == existing.identity.fingerprint:
                if new_finding.classification.severity != existing.classification.severity:
                    relationships.append(EvidenceRelationship(
                        source_finding_id=new_finding.identity.finding_id,
                        target_finding_id=existing.identity.finding_id,
                        relationship_type=RelationshipType.CONFLICTS_WITH,
                        confidence=0.8,
                        reason="Same fingerprint but conflicting severity assessments.",
                    ))

        return relationships
