from typing import Any, Protocol


class Orchestrator(Protocol):
    """Interface for the core orchestrator."""

    async def coordinate(self, target: Any) -> None:
        """Coordinate the security analysis and reasoning process."""
        ...
