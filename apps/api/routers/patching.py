import uuid
from typing import Any
from fastapi import APIRouter, HTTPException, BackgroundTasks

from core.remediation.engine import RemediationEngine
from core.remediation.models import RemediationArtifact, PatchRequest, RemediationStatus
from core.remediation.provider import MockPatchProvider

router = APIRouter(tags=["Patching"])

# Dependency Injection Placeholder
patch_engine = RemediationEngine(MockPatchProvider(), workspace_root=".")
patch_results: dict[str, RemediationArtifact] = {}
patch_worktrees: dict[str, str] = {}


@router.post("/create", response_model=dict)
async def create_patch(req: PatchRequest, background_tasks: BackgroundTasks) -> dict:
    """Generate and apply a candidate patch in an isolated worktree."""
    
    async def _execute():
        artifact, worktree = await patch_engine.generate_and_apply(req)
        if artifact:
            patch_results[artifact.patch_id] = artifact
            if worktree:
                patch_worktrees[artifact.patch_id] = worktree
                
    background_tasks.add_task(_execute)
    
    return {"message": "Patch generation started", "finding_id": req.finding_id}


@router.get("/{patch_id}", response_model=RemediationArtifact)
async def get_patch(patch_id: str) -> RemediationArtifact:
    """Get the status of a generated patch."""
    if patch_id not in patch_results:
        raise HTTPException(status_code=404, detail="Patch not found")
    return patch_results[patch_id]


@router.delete("/{patch_id}")
async def reject_patch(patch_id: str) -> dict:
    """Reject a patch and destroy its isolated worktree."""
    if patch_id not in patch_results:
        raise HTTPException(status_code=404, detail="Patch not found")
        
    artifact = patch_results[patch_id]
    artifact.status = RemediationStatus.REJECTED
    
    worktree = patch_worktrees.get(patch_id)
    if worktree:
        await patch_engine.reject_and_cleanup(worktree)
        del patch_worktrees[patch_id]
        
    return {"message": "Patch rejected and isolated environment destroyed."}
