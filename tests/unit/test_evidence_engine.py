import pytest

from core.evidence.correlation import EvidenceCorrelator
from core.evidence.enums import EvidenceType, Severity
from core.evidence.fingerprint import generate_finding_fingerprint
from core.evidence.graph import EvidenceGraph
from core.evidence.models import (
    FindingClassification,
    FindingEvidence,
    FindingIdentity,
    FindingLocation,
    SecurityFinding,
)
from core.evidence.repository import InMemoryEvidenceRepository


@pytest.fixture
def evidence_repo():
    return InMemoryEvidenceRepository()


@pytest.fixture
def correlator():
    return EvidenceCorrelator()


@pytest.fixture
def graph(evidence_repo, correlator):
    return EvidenceGraph(evidence_repo, correlator)


def create_test_finding(rule_id: str, file_path: str, line: int, source: str) -> SecurityFinding:
    finding = SecurityFinding(
        identity=FindingIdentity(fingerprint="temp"),
        classification=FindingClassification(
            vulnerability_type=rule_id,
            severity=Severity.HIGH,
        ),
        location=FindingLocation(
            repository="/test/repo",
            file=file_path,
            line=line,
        )
    )
    # Set proper deterministic fingerprint
    finding.identity.fingerprint = generate_finding_fingerprint(finding)
    
    evidence = FindingEvidence(
        source=source,
        evidence_type=EvidenceType.STATIC_ANALYSIS,
        summary="Test evidence",
    )
    finding.add_evidence(evidence)
    return finding


def test_deterministic_fingerprint():
    f1 = create_test_finding("sql_injection", "app/main.py", 42, "semgrep")
    f2 = create_test_finding("sql_injection", "app/main.py", 42, "zap")
    f3 = create_test_finding("xss", "app/main.py", 42, "semgrep")
    
    assert f1.identity.fingerprint == f2.identity.fingerprint
    assert f1.identity.fingerprint != f3.identity.fingerprint


@pytest.mark.asyncio
async def test_evidence_graph_deduplication(graph, evidence_repo):
    f1 = create_test_finding("sql_injection", "app/main.py", 42, "semgrep")
    f2 = create_test_finding("sql_injection", "app/main.py", 42, "zap")
    
    await graph.add_finding(f1)
    await graph.add_finding(f2)
    
    # Should only be one finding in the repository due to deduplication
    findings = await evidence_repo.list()
    assert len(findings) == 1
    
    # But it should have two pieces of evidence
    assert len(findings[0].evidence) == 2
    
    # And one relationship
    rels = await graph.get_relationships_for_finding(findings[0].identity.finding_id)
    assert len(rels) == 1
    assert rels[0].relationship_type == "CORROBORATES"


def test_confidence_calculation(correlator):
    f1 = create_test_finding("sql_injection", "app/main.py", 42, "semgrep")
    
    # Base confidence calculation
    conf_base = correlator.calculate_confidence(f1)
    
    # Confidence should boost with corroboration
    f2 = create_test_finding("sql_injection", "app/main.py", 42, "zap")
    conf_boosted = correlator.calculate_confidence(f1, [f2])
    
    assert conf_boosted > conf_base
