from typing import Any, Protocol


class RegressionEngine(Protocol):
    """Interface for the regression testing engine."""

    async def run_regression(self, patch: Any) -> Any:
        """Run regression tests against a patch."""
        ...
