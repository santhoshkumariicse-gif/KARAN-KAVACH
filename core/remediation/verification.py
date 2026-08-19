import ast

class SemanticVerifier:
    """Verifies patches semantically and detects test-tampering."""
    
    @staticmethod
    def detect_test_tampering(original_tests_source: str, patched_tests_source: str) -> bool:
        """
        Parses the AST of the test files to ensure the patch didn't
        just delete the failing test or weaken assertions.
        """
        try:
            original_ast = ast.parse(original_tests_source)
            patched_ast = ast.parse(patched_tests_source)
            
            # Simple heuristic: number of test functions should not decrease
            original_tests = [n for n in ast.walk(original_ast) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
            patched_tests = [n for n in ast.walk(patched_ast) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
            
            if len(patched_tests) < len(original_tests):
                return True # Tampering detected!
                
            return False
        except SyntaxError:
            # If the patch introduced a syntax error, reject it
            return True

    @staticmethod
    def verify_behavior(negative_test_passed: bool, positive_test_passed: bool) -> bool:
        """
        Requires both:
        - Negative: Malicious input blocked.
        - Positive: Legitimate input allowed.
        """
        return negative_test_passed and positive_test_passed
