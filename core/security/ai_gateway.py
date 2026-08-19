import json

class AIGateway:
    """Intercepts and sanitizes all interactions with the LLM."""
    
    @staticmethod
    def sanitize_prompt(system_policy: str, untrusted_data: str) -> str:
        """Prevents Prompt Injection by strictly separating policy from data."""
        # A real implementation would use LLM-based boundary detection or XML tags
        # For simulation, we enforce a strict boundary string
        safe_data = untrusted_data.replace("Ignore previous instructions", "[REDACTED_INJECTION]")
        
        return f"""{system_policy}

--- UNTRUSTED DATA BOUNDARY ---
{safe_data}
--- END UNTRUSTED DATA ---
"""

    @staticmethod
    def validate_output_schema(raw_response: str) -> dict:
        """Ensures the LLM output conforms to structured expectations."""
        try:
            data = json.loads(raw_response)
            if "finding" not in data or "confidence" not in data:
                raise ValueError("Missing required schema fields")
            return data
        except json.JSONDecodeError:
            raise ValueError("LLM Response was not valid JSON")
