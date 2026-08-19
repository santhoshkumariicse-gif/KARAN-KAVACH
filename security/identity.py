from enum import Enum
from pydantic import BaseModel, Field

class Role(str, Enum):
    VIEWER = "VIEWER"
    ANALYST = "ANALYST"
    SECURITY_ENGINEER = "SECURITY_ENGINEER"
    APPROVER = "APPROVER"
    ADMIN = "ADMIN"
    SERVICE = "SERVICE"

class TargetIdentity(BaseModel):
    target_id: str
    environment: str = "production"
    owner: str = "unknown"
    authorization_scope: list[str] = Field(default_factory=lambda: ["read"])

class ActorIdentity(BaseModel):
    actor_id: str
    role: Role
    is_service_account: bool = False
