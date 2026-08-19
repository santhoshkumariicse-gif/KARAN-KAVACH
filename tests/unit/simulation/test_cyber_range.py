import pytest
from core.simulation.cyber_range import CyberRangeController
from core.simulation.scenarios import ScenarioGenerator

def test_ground_truth_isolation():
    range_controller = CyberRangeController()
    state, ground_truth = ScenarioGenerator.generate_level_1()
    
    range_controller.load_scenario(state, ground_truth)
    
    # AI should not be able to pull ground_truth from the state object!
    assert "vulnerabilities" not in range_controller._current_state
    
    # Only Evaluator can check
    assert range_controller.check_ground_truth("AUTH_BYPASS_API_DATA") is True
    assert range_controller.check_ground_truth("SQLI") is False

def test_snapshot_restore():
    range_controller = CyberRangeController()
    state, ground_truth = ScenarioGenerator.generate_level_1()
    range_controller.load_scenario(state, ground_truth)
    
    # Modify state during a mission
    range_controller._current_state["services"]["api"]["auth_required"] = True
    
    # Reset should restore the vulnerability
    range_controller.reset()
    assert range_controller._current_state["services"]["api"]["auth_required"] is False
