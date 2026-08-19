from typing import Any, Protocol


class Validator(Protocol):
    """Interface for the validation engine."""

    async def validate(self, hypothesis: Any) -> Any:
        """Attempt to validate an attack hypothesis."""
        ...
