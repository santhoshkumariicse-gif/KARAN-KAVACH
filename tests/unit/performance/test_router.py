import pytest
from core.performance.router import SmartModelRouter, Complexity

def test_model_router():
    assert SmartModelRouter.classify_task("hash_verification") == Complexity.TRIVIAL
    assert SmartModelRouter.route_task("hash_verification") == "DETERMINISTIC_ENGINE"
    
    assert SmartModelRouter.classify_task("code_summarization") == Complexity.MODERATE
    assert SmartModelRouter.route_task("code_summarization") == "LOCAL_INT8_MODEL"
    
    assert SmartModelRouter.classify_task("deep_vulnerability_analysis") == Complexity.COMPLEX
    assert SmartModelRouter.route_task("deep_vulnerability_analysis") == "PRIMARY_LARGE_MODEL"
