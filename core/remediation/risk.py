from enum import Enum
from pydantic import BaseModel

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class PatchMetrics(BaseModel):
    files_changed: int
    lines_added: int
    lines_deleted: int
    modifies_dependencies: bool
    modifies_auth: bool

class PatchRiskScorer:
    """Calculates risk of deploying an autonomous patch."""
    
    @staticmethod
    def calculate_risk(metrics: PatchMetrics) -> RiskLevel:
        score = 0
        
        # Volume metrics
        if metrics.files_changed > 3:
            score += 2
        if metrics.lines_added + metrics.lines_deleted > 50:
            score += 2
            
        # Security sensitivity
        if metrics.modifies_auth:
            score += 5
        if metrics.modifies_dependencies:
            score += 3
            
        # Classification
        if score >= 5:
            return RiskLevel.HIGH
        if score >= 3:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW
