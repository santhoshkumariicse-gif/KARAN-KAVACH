from enum import Enum

class Complexity(str, Enum):
    TRIVIAL = "TRIVIAL"
    MODERATE = "MODERATE"
    COMPLEX = "COMPLEX"

class SmartModelRouter:
    """Routes tasks to deterministic logic, small models, or large models."""
    
    @staticmethod
    def classify_task(task_type: str) -> Complexity:
        if task_type in ["hash_verification", "schema_validation", "dependency_lookup"]:
            return Complexity.TRIVIAL
        if task_type in ["code_summarization", "basic_reasoning"]:
            return Complexity.MODERATE
        return Complexity.COMPLEX
        
    @staticmethod
    def route_task(task_type: str) -> str:
        complexity = SmartModelRouter.classify_task(task_type)
        if complexity == Complexity.TRIVIAL:
            return "DETERMINISTIC_ENGINE"
        if complexity == Complexity.MODERATE:
            return "LOCAL_INT8_MODEL"
        return "PRIMARY_LARGE_MODEL"
