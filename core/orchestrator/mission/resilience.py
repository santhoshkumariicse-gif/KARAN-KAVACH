from typing import Callable, Any

class CircuitBreaker:
    """Prevents the orchestrator from hammering a failing dependency."""
    def __init__(self, failure_threshold: int = 3):
        self.failure_threshold = failure_threshold
        self.failures = 0
        self.is_open = False
        
    def execute(self, func: Callable, *args, **kwargs) -> Any:
        if self.is_open:
            raise RuntimeError("Circuit breaker is OPEN. Dependency is blocked.")
            
        try:
            result = func(*args, **kwargs)
            self.failures = 0 # Reset on success
            return result
        except Exception as e:
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self.is_open = True
            raise e

class QuarantineManager:
    """Isolates bad artifacts before they can crash the system."""
    def __init__(self):
        self.quarantine_vault = []
        
    def quarantine(self, artifact_id: str, reason: str, artifact_data: Any):
        self.quarantine_vault.append({
            "artifact_id": artifact_id,
            "reason": reason,
            "data": artifact_data
        })
