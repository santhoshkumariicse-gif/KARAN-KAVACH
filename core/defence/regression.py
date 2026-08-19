from typing import List

class IntelligentRegressionSelector:
    """Selects specific regression tests based on drift and graph relationships."""
    
    def __init__(self, knowledge_graph):
        self.knowledge_graph = knowledge_graph
        
    def select_tests(self, drifted_component_id: str) -> List[str]:
        """
        Instead of running the entire regression suite,
        only run tests mapped to this component or its dependents.
        """
        tests_to_run = []
        # In a real implementation, we'd query graph.edges[drifted_component_id] 
        # to find dependent services and their mapped regression tests.
        
        # Simple mock logic based on naming convention
        if "auth" in drifted_component_id.lower():
            tests_to_run.extend(["test_login_flow", "test_jwt_validation", "test_rbac"])
        elif "db" in drifted_component_id.lower():
            tests_to_run.extend(["test_sql_injection", "test_data_isolation"])
        else:
            tests_to_run.append("test_general_health")
            
        return tests_to_run
