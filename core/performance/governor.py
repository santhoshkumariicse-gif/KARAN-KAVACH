import time

class MissionResourceGovernor:
    """Manages system backpressure for extreme performance efficiency."""
    
    def __init__(self, max_concurrent_tasks: int = 10):
        self.max_concurrent_tasks = max_concurrent_tasks
        self.active_tasks = 0
        
    def acquire_slot(self, timeout_sec: int = 5) -> bool:
        start_time = time.time()
        while self.active_tasks >= self.max_concurrent_tasks:
            if time.time() - start_time > timeout_sec:
                return False # Backpressure rejected request
            time.sleep(0.1) # Simulate async wait
            
        self.active_tasks += 1
        return True
        
    def release_slot(self):
        if self.active_tasks > 0:
            self.active_tasks -= 1
