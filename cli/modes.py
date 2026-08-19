from typing import Dict, Any

class ModeProfile:
    @staticmethod
    def load_edge_profile() -> Dict[str, Any]:
        """Designed for constrained hardware."""
        return {
            "mode": "EDGE",
            "model_preference": "LOCAL_INT8",
            "max_concurrency": 2,
            "cache_aggressiveness": "HIGH",
            "fuzzing_budget": 100 # Tight budget
        }
        
    @staticmethod
    def load_lite_profile() -> Dict[str, Any]:
        """Disables expensive components like Fuzzing."""
        return {
            "mode": "LITE",
            "fuzzing_enabled": False,
            "model_preference": "LOCAL_FP16",
            "max_concurrency": 4
        }
        
    @staticmethod
    def load_standard_profile() -> Dict[str, Any]:
        return {
            "mode": "STANDARD",
            "fuzzing_enabled": True,
            "model_preference": "PRIMARY",
            "max_concurrency": 10
        }
