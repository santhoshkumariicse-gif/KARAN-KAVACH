import re
from typing import Any

class SecretRedactor:
    """Detects and scrubs synthetic secrets/keys from logs and event payloads."""
    
    # Common secret patterns (Simplified for demo)
    PATTERNS = [
        re.compile(r"AKIA[0-9A-Z]{16}"), # Mock AWS Key
        re.compile(r"sk-[a-zA-Z0-9]{47,}"), # Mock OpenAI Key
        re.compile(r"(?i)(password|secret|token)['\"]?\s*[:=]\s*['\"]([^'\"]+)['\"]") # General assignments
    ]
    
    REDACTED_TEXT = "[REDACTED_SECRET]"
    
    @classmethod
    def redact_string(cls, text: str) -> str:
        if not isinstance(text, str):
            return text
            
        redacted = text
        for pattern in cls.PATTERNS:
            # Handle group-based generic patterns differently
            if "password" in pattern.pattern.lower():
                redacted = pattern.sub(rf"\1: '{cls.REDACTED_TEXT}'", redacted)
            else:
                redacted = pattern.sub(cls.REDACTED_TEXT, redacted)
                
        return redacted

    @classmethod
    def redact_dict(cls, data: dict[str, Any]) -> dict[str, Any]:
        """Recursively redact secrets from a dictionary (e.g. Event Payload)."""
        redacted = {}
        for k, v in data.items():
            is_sensitive_key = any(w in k.lower() for w in ["password", "secret", "token", "key"])
            if isinstance(v, str):
                if is_sensitive_key:
                    redacted[k] = cls.REDACTED_TEXT
                else:
                    redacted[k] = cls.redact_string(v)
            elif isinstance(v, dict):
                redacted[k] = cls.redact_dict(v)
            elif isinstance(v, list):
                redacted[k] = [cls.REDACTED_TEXT if is_sensitive_key else (cls.redact_string(i) if isinstance(i, str) else i) for i in v]
            else:
                redacted[k] = v
        return redacted
