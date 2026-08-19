from typing import Any, Protocol


class RemediationEngine(Protocol):
    """Interface for the patching engine."""

    async def generate_patch(self, finding: Any) -> Any:
        """Generate a patch for a confirmed finding."""
        ...
