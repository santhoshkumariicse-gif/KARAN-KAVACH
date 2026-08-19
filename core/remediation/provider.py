from typing import Protocol, runtime_checkable
from core.remediation.models import PatchRequest, PatchProposal, FileChange

@runtime_checkable
class PatchProvider(Protocol):
    """Abstract interface for generating candidate patches."""

    async def generate_patch(self, request: PatchRequest, context_metadata: dict) -> PatchProposal:
        """Generate a patch proposal based on the request and context."""
        ...


class MockPatchProvider(PatchProvider):
    """Deterministic mock provider for testing patch boundaries."""

    async def generate_patch(self, request: PatchRequest, context_metadata: dict) -> PatchProposal:
        file_path = request.affected_files[0] if request.affected_files else "app/main.py"
        
        # Simulate a safe patch
        return PatchProposal(
            finding_id=request.finding_id,
            strategy=request.approved_strategy,
            summary="Mock patch fixing the vulnerability safely.",
            file_changes=[
                FileChange(
                    file_path=file_path,
                    operation="MODIFY",
                    proposed_change="# Patched by MockPatchProvider\nprint('Secure implementation')"
                )
            ],
            expected_security_effect="Input is now parameterized.",
            confidence=0.9
        )


class LLMPatchProvider(PatchProvider):
    """Placeholder for remote LLM patch generation."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def generate_patch(self, request: PatchRequest, context_metadata: dict) -> PatchProposal:
        raise NotImplementedError("LLM Provider requires API integration.")
