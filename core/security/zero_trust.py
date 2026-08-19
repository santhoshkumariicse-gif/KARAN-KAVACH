from pydantic import BaseModel
import time
from typing import List

class CapabilityToken(BaseModel):
    agent_id: str
    allowed_tools: List[str]
    allowed_targets: List[str]
    allowed_operations: List[str]
    expires_at: float

class RBACEnforcer:
    """Zero-Trust Capability Manager."""
    
    @staticmethod
    def issue_token(agent_id: str, tools: List[str], targets: List[str], ops: List[str], duration_sec: int = 300) -> CapabilityToken:
        return CapabilityToken(
            agent_id=agent_id,
            allowed_tools=tools,
            allowed_targets=targets,
            allowed_operations=ops,
            expires_at=time.time() + duration_sec
        )
        
    @staticmethod
    def verify_access(token: CapabilityToken, tool: str, target: str, operation: str) -> bool:
        if time.time() > token.expires_at:
            return False # Token expired
        if tool not in token.allowed_tools:
            return False
        if target not in token.allowed_targets and "*" not in token.allowed_targets:
            return False
        if operation not in token.allowed_operations and "*" not in token.allowed_operations:
            return False
        return True
