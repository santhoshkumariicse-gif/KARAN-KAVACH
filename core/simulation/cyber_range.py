import copy
from typing import Dict, Any

class CyberRangeController:
    """Manages the isolated digital twin environment and snapshots."""
    
    def __init__(self):
        self._current_state: Dict[str, Any] = {}
        self._snapshots: Dict[str, Dict[str, Any]] = {}
        self._ground_truth: Dict[str, Any] = {}
        
    def load_scenario(self, state: Dict[str, Any], ground_truth: Dict[str, Any]):
        """Loads a scenario and isolates ground truth from the AI."""
        self._current_state = copy.deepcopy(state)
        self._ground_truth = copy.deepcopy(ground_truth)
        self.save_snapshot("initial")
        
    def save_snapshot(self, snapshot_id: str):
        self._snapshots[snapshot_id] = copy.deepcopy(self._current_state)
        
    def restore_snapshot(self, snapshot_id: str) -> bool:
        if snapshot_id in self._snapshots:
            self._current_state = copy.deepcopy(self._snapshots[snapshot_id])
            return True
        return False
        
    def reset(self):
        """Restores to the initial snapshot."""
        self.restore_snapshot("initial")
        
    def check_ground_truth(self, ai_finding: str) -> bool:
        """Evaluator only. The AI cannot call this directly during a mission."""
        return ai_finding in self._ground_truth.get("vulnerabilities", [])
