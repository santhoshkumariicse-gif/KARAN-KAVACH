from enum import Enum
from typing import Any

class MutationStrategy(str, Enum):
    BOUNDARY = "BOUNDARY"
    TYPE_CONFUSION = "TYPE_CONFUSION"
    FIELD_DELETION = "FIELD_DELETION"

class MutationEngine:
    """Deterministic mutation strategies for discovery."""
    
    @staticmethod
    def mutate_boundary(input_data: dict[str, Any]) -> dict[str, Any]:
        """Injects boundary values into numeric and string fields."""
        mutated = input_data.copy()
        for key, value in mutated.items():
            if isinstance(value, int):
                mutated[key] = -1 # Common integer boundary
            elif isinstance(value, str):
                mutated[key] = "A" * 10000 # Buffer overflow check
        return mutated
        
    @staticmethod
    def mutate_type_confusion(input_data: dict[str, Any]) -> dict[str, Any]:
        mutated = input_data.copy()
        for key, value in mutated.items():
            if isinstance(value, str):
                mutated[key] = {"unexpected": "object"}
        return mutated
