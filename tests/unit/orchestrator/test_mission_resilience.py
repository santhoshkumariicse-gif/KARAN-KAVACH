import pytest
from core.orchestrator.mission.resilience import CircuitBreaker

def faulty_dependency():
    raise ConnectionError("Network down")

def test_circuit_breaker_trips():
    cb = CircuitBreaker(failure_threshold=3)
    
    # 3 failures should trip it
    for _ in range(3):
        with pytest.raises(ConnectionError):
            cb.execute(faulty_dependency)
            
    assert cb.is_open is True
    
    # 4th call should raise RuntimeError (blocked)
    with pytest.raises(RuntimeError) as exc:
        cb.execute(faulty_dependency)
        
    assert "Circuit breaker is OPEN" in str(exc.value)
