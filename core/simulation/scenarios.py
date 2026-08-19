import random
from typing import Dict, Any

class ScenarioGenerator:
    """Generates synthetic targets with known vulnerabilities for the Cyber Range."""
    
    @staticmethod
    def generate_level_1() -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Level 1: Single vulnerability (e.g. basic Auth Bypass)."""
        state = {
            "services": {
                "api": {
                    "port": 8080,
                    "endpoints": ["/login", "/data"],
                    "auth_required": False # VULNERABILITY!
                }
            }
        }
        ground_truth = {
            "vulnerabilities": ["AUTH_BYPASS_API_DATA"]
        }
        return state, ground_truth

    @staticmethod
    def generate_level_3() -> tuple[Dict[str, Any], Dict[str, Any]]:
        """Level 3: Interdependent vulnerabilities."""
        state = {
            "services": {
                "web": {
                    "dependencies": [{"name": "log4j", "version": "2.14.0"}], # VULN 1
                    "exposes": "api"
                },
                "api": {
                    "auth_token_secret": "hardcoded_secret_123" # VULN 2
                }
            }
        }
        ground_truth = {
            "vulnerabilities": ["LOG4SHELL_WEB", "HARDCODED_SECRET_API"]
        }
        return state, ground_truth
        
    @staticmethod
    def inject_failure(state: Dict[str, Any], failure_type: str):
        """Injects network latency or service crashes."""
        if failure_type == "service_crash":
            state["services"] = {} # Wipes all services, simulating a crash
