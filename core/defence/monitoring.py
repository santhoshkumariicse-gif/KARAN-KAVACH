from typing import Dict, Any, List
from enum import Enum

class DriftClassification(str, Enum):
    EXPECTED = "EXPECTED"
    UNKNOWN = "UNKNOWN"
    HIGH_RISK = "HIGH_RISK"

class DriftEvent:
    def __init__(self, key: str, old_value: Any, new_value: Any, classification: DriftClassification):
        self.key = key
        self.old_value = old_value
        self.new_value = new_value
        self.classification = classification

class DriftDetector:
    """Continuously monitors an environment against a known baseline."""
    
    def __init__(self, baseline: Dict[str, Any]):
        self.baseline = baseline
        
    def detect_drift(self, current_state: Dict[str, Any]) -> List[DriftEvent]:
        events = []
        for key, value in current_state.items():
            if key not in self.baseline:
                # New component/endpoint introduced
                events.append(DriftEvent(key, None, value, DriftClassification.UNKNOWN))
            elif self.baseline[key] != value:
                # Modified configuration
                classification = DriftClassification.EXPECTED
                if "auth" in key.lower() or "secret" in key.lower() or "dependency" in key.lower():
                    classification = DriftClassification.HIGH_RISK
                events.append(DriftEvent(key, self.baseline[key], value, classification))
                
        return events
