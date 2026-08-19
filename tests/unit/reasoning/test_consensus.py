import pytest
from core.reasoning.consensus import MultiAgentConsensus, AgentVerdict
from core.evidence.graph import ConfidenceLevel

def test_unanimous_vulnerable_consensus():
    verdicts = [AgentVerdict.VULNERABLE, AgentVerdict.VULNERABLE]
    confidence = MultiAgentConsensus.evaluate(verdicts)
    # LIKELY because validation must occur to push it to CONFIRMED
    assert confidence == ConfidenceLevel.LIKELY

def test_contradiction_yields_inconclusive():
    verdicts = [AgentVerdict.VULNERABLE, AgentVerdict.SAFE]
    confidence = MultiAgentConsensus.evaluate(verdicts)
    # Contradiction requires fallback or validation
    assert confidence == ConfidenceLevel.INCONCLUSIVE

def test_empty_verdicts():
    confidence = MultiAgentConsensus.evaluate([])
    assert confidence == ConfidenceLevel.INCONCLUSIVE
