from typing import Any, Protocol, runtime_checkable

from tools.enums import ScannerType
from tools.models import ScanContext, ScanResult, ScanTarget


@runtime_checkable
class SecurityScanner(Protocol):
    """Interface for all security scanners."""
    
    @property
    def scanner_name(self) -> str:
        """Return the unique name of the scanner (e.g., 'semgrep')."""
        ...
        
    @property
    def scanner_type(self) -> ScannerType:
        """Return the type of the scanner."""
        ...

    async def check_availability(self) -> dict[str, Any]:
        """
        Check if the tool is available and authorized to run.
        
        Returns:
            dict with 'available' (bool), 'version' (str), 'status' (str).
        """
        ...

    async def scan(
        self,
        target: ScanTarget,
        context: ScanContext,
    ) -> ScanResult:
        """
        Execute a scan against the target.
        
        Returns a normalized ScanResult containing canonical SecurityFinding objects.
        """
        ...
