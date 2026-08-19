from typing import Any, Protocol


class ReasoningEngine(Protocol):
    """Interface for the reasoning engine."""

    async def analyze(self, findings: list[Any]) -> list[Any]:
        """Analyze findings and create attack hypotheses."""
        ...
