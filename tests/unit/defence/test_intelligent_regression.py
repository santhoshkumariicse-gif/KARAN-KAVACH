import pytest
from core.defence.regression import IntelligentRegressionSelector

def test_intelligent_regression_selection():
    # Mocking knowledge graph empty for simple implementation test
    selector = IntelligentRegressionSelector(knowledge_graph=None)
    
    auth_tests = selector.select_tests("backend_auth_service")
    assert "test_login_flow" in auth_tests
    assert "test_sql_injection" not in auth_tests
    
    db_tests = selector.select_tests("primary_db_instance")
    assert "test_sql_injection" in db_tests
    assert "test_login_flow" not in db_tests
