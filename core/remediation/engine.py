import structlog
import uuid
import asyncio

from core.remediation.git_isolation import GitWorktreeManager
from core.remediation.models import RemediationArtifact, PatchRequest, RemediationStatus
from core.remediation.provider import PatchProvider
from core.remediation.validator import PatchValidator

logger = structlog.get_logger(__name__)


class RemediationEngine:
    """Coordinates patch generation and isolation."""

    def __init__(self, provider: PatchProvider, workspace_root: str):
        self.provider = provider
        self.workspace_root = workspace_root
        self.validator = PatchValidator(workspace_root)
        self.worktree_manager = GitWorktreeManager(workspace_root)

    async def generate_and_apply(self, request: PatchRequest) -> tuple[RemediationArtifact | None, str | None]:
        """
        Generates a patch proposal, validates it, and applies it to an isolated worktree.
        Returns (RemediationArtifact, WorktreePath) or (None, ErrorMessage).
        """
        logger.info("PATCH_REQUESTED", finding_id=request.finding_id)
        
        # 1. Generate Proposal
        try:
            proposal = await self.provider.generate_patch(request, {})
            logger.info("PATCH_GENERATED", proposal_id=proposal.proposal_id)
        except Exception as e:
            logger.exception("Patch generation failed", error=str(e))
            return None, f"Generation failed: {e}"

        # 2. Validate Boundary Constraints
        is_valid, reason = self.validator.validate_proposal(proposal)
        if not is_valid:
            logger.error("PATCH_REJECTED", reason=reason)
            return None, f"Validation failed: {reason}"

        # 3. Apply in Isolated Worktree
        worktree_path = None
        try:
            branch_name = f"patch-{proposal.proposal_id[:8]}"
            worktree_path = await self.worktree_manager.create_worktree(branch_name)
            
            for change in proposal.file_changes:
                await self.worktree_manager.apply_file_changes(worktree_path, change.file_path, change.proposed_change)
                
            commit_hash = await self.worktree_manager.commit_changes(worktree_path, f"Apply patch for {request.finding_id}")
            logger.info("PATCH_APPLIED", commit=commit_hash, worktree=worktree_path)
            
            artifact = RemediationArtifact(
                proposal_id=proposal.proposal_id,
                finding_id=request.finding_id,
                files_changed=[c.file_path for c in proposal.file_changes],
                diff_reference=commit_hash,
                status=RemediationStatus.APPLIED
            )
            return artifact, worktree_path
            
        except Exception as e:
            logger.exception("Failed to apply patch in worktree")
            if worktree_path:
                await self.worktree_manager.destroy_worktree(worktree_path)
            return None, f"Application failed: {e}"

    async def reject_and_cleanup(self, worktree_path: str) -> None:
        """Clean up a rejected or failed patch worktree."""
        if worktree_path:
            await self.worktree_manager.destroy_worktree(worktree_path)
