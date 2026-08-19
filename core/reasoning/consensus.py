from enum import Enum
from core.evidence.graph import ConfidenceLevel

class AgentVerdict(str, Enum):
    VULNERABLE = "VULNERABLE"
    SAFE = "SAFE"
    NEEDS_INFO = "NEEDS_INFO"

class MultiAgentConsensus:
    """Derives consensus from multiple specialized reasoning agents."""

    @staticmethod
    def evaluate(verdicts: list[AgentVerdict]) -> ConfidenceLevel:
        if not verdicts:
            return ConfidenceLevel.INCONCLUSIVE
            
        unique_verdicts = set(verdicts)
        
        if len(unique_verdicts) > 1:
            # Contradiction detected!
            return ConfidenceLevel.INCONCLUSIVE
            
        verdict = list(unique_verdicts)[0]
        
        if verdict == AgentVerdict.VULNERABLE:
            # Requires validation to become CONFIRMED
            return ConfidenceLevel.LIKELY 
            
        if verdict == AgentVerdict.SAFE:
            return ConfidenceLevel.DISPROVEN
            
        return ConfidenceLevel.INCONCLUSIVE
