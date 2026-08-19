import pytest
from security.identity import ActorIdentity, TargetIdentity, Role
from security.policy import PolicyEngine, PolicyDecision, Operation

def test_viewer_role_cannot_execute_scans():
    actor = ActorIdentity(actor_id="user1", role=Role.VIEWER)
    target = TargetIdentity(target_id="repo1")
    
    decision = PolicyEngine.evaluate(actor, target, Operation.EXECUTE_SCAN)
    assert decision == PolicyDecision.DENY

def test_security_engineer_can_create_patches():
    actor = ActorIdentity(actor_id="user2", role=Role.SECURITY_ENGINEER)
    # Using non-production environment
    target = TargetIdentity(target_id="repo1", environment="staging")
    
    decision = PolicyEngine.evaluate(actor, target, Operation.CREATE_PATCH)
    assert decision == PolicyDecision.ALLOW

def test_production_patching_requires_approval():
    actor = ActorIdentity(actor_id="user2", role=Role.SECURITY_ENGINEER)
    # Using production environment
    target = TargetIdentity(target_id="repo1", environment="production")
    
    decision = PolicyEngine.evaluate(actor, target, Operation.CREATE_PATCH)
    # The policy engine must intercept and require an approval gate
    assert decision == PolicyDecision.REQUIRE_APPROVAL

def test_service_account_can_execute_autonomously():
    actor = ActorIdentity(actor_id="svc-patcher", role=Role.SERVICE, is_service_account=True)
    target = TargetIdentity(target_id="repo1", environment="production")
    
    # Internal air-gapped services can operate but are sandboxed elsewhere
    decision = PolicyEngine.evaluate(actor, target, Operation.CREATE_PATCH)
    assert decision == PolicyDecision.ALLOW
