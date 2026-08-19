import uuid
from fastapi import APIRouter, HTTPException

from core.evidence.repository import InMemoryEvidenceRepository
from core.remediation.models import RemediationArtifact
from core.regression.engine import RegressionEngine
from core.regression.models import ProofArtifact, RegressionResult
from core.assurance.engine import AssuranceEngine
from core.regression.replay import AttackReplayer
from core.validation.executor import ValidationExecutor
from core.validation.policy import PolicyEngine
from core.validation.sandbox import MockSandboxProvider

router = APIRouter(tags=["Proof"])

# Dependency Injection placeholders
evidence_repo = InMemoryEvidenceRepository()
policy = PolicyEngine()
sandbox = MockSandboxProvider()
validation_executor = ValidationExecutor(policy, sandbox, evidence_repo)

replayer = AttackReplayer(validation_executor)
regression_engine = RegressionEngine(replayer)
proof_engine = AssuranceEngine()

regression_results: dict[str, RegressionResult] = {}
proof_results: dict[str, ProofArtifact] = {}


@router.post("/regression/run/{patch_id}", response_model=RegressionResult)
async def run_regression(patch_id: str, worktree_path: str) -> RegressionResult:
    """Run regression and replay tests on a patched worktree."""
    
    # In a full system, original_validation would be fetched from the DB
    result = await regression_engine.run_regression(patch_id, worktree_path, original_validation_request=None)
    regression_results[result.regression_id] = result
    
    return result


@router.get("/regression/{regression_id}", response_model=RegressionResult)
async def get_regression(regression_id: str) -> RegressionResult:
    if regression_id not in regression_results:
        raise HTTPException(status_code=404, detail="Regression result not found")
    return regression_results[regression_id]
