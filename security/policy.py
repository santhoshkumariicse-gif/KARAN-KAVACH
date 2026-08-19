from enum import Enum
from typing import Any
from security.identity import ActorIdentity, TargetIdentity, Role

class PolicyDecision(str, Enum):
    ALLOW = "ALLOW"
    DENY = "DENY"
    REQUIRE_APPROVAL = "REQUIRE_APPROVAL"

class Operation(str, Enum):
    READ_FINDING = "finding.read"
    EXECUTE_SCAN = "scan.execute"
    EXECUTE_VALIDATION = "validation.execute"
    CREATE_PATCH = "patch.create"
    APPROVE_PATCH = "patch.approve"
    EXECUTE_REGRESSION = "regression.execute"
    MANAGE_POLICY = "policy.manage"

class PolicyEngine:
    """Evaluates Zero-Trust RBAC and Target Scope permissions."""

    # Define minimal RBAC matrix
    ROLE_PERMISSIONS = {
        Role.VIEWER: {Operation.READ_FINDING},
        Role.ANALYST: {Operation.READ_FINDING, Operation.EXECUTE_SCAN},
        Role.SECURITY_ENGINEER: {
            Operation.READ_FINDING, Operation.EXECUTE_SCAN, 
            Operation.EXECUTE_VALIDATION, Operation.CREATE_PATCH, 
            Operation.EXECUTE_REGRESSION
        },
        Role.APPROVER: {Operation.READ_FINDING, Operation.APPROVE_PATCH},
        Role.ADMIN: set(Operation), # All permissions
        Role.SERVICE: set(Operation) # Internal microservices have full execution rights but are isolated
    }

    @classmethod
    def evaluate(cls, actor: ActorIdentity, target: TargetIdentity, operation: Operation) -> PolicyDecision:
        # 1. RBAC Check
        allowed_operations = cls.ROLE_PERMISSIONS.get(actor.role, set())
        if operation not in allowed_operations:
            return PolicyDecision.DENY
            
        # 2. Target Scope Check (Simulated environment boundaries)
        if operation == Operation.CREATE_PATCH and target.environment == "production":
            # Direct patching to production requires explicit approval gate
            if actor.role != Role.SERVICE:
                return PolicyDecision.REQUIRE_APPROVAL
                
        return PolicyDecision.ALLOW
