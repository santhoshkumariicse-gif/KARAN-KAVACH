import structlog

from tools.enums import ScannerType
from tools.interfaces import SecurityScanner

logger = structlog.get_logger(__name__)


class ScannerRegistry:
    """Registry for discovering and managing security scanners."""

    def __init__(self) -> None:
        self._scanners: dict[str, SecurityScanner] = {}

    def register(self, scanner: SecurityScanner) -> None:
        """Register a new scanner."""
        name = scanner.scanner_name.lower()
        if name in self._scanners:
            logger.warning("Overwriting existing scanner in registry", scanner_name=name)
        self._scanners[name] = scanner
        logger.debug("Scanner registered", scanner_name=name, scanner_type=scanner.scanner_type.value)

    def unregister(self, scanner_name: str) -> None:
        """Remove a scanner from the registry."""
        self._scanners.pop(scanner_name.lower(), None)

    def get(self, scanner_name: str) -> SecurityScanner | None:
        """Get a specific scanner by name."""
        return self._scanners.get(scanner_name.lower())

    def get_by_type(self, scanner_type: ScannerType) -> list[SecurityScanner]:
        """Get all scanners of a specific type."""
        return [s for s in self._scanners.values() if s.scanner_type == scanner_type]

    def list_scanners(self) -> list[SecurityScanner]:
        """List all registered scanners."""
        return list(self._scanners.values())

    async def discover_capabilities(self) -> dict[str, dict]:
        """Check availability of all registered scanners."""
        capabilities = {}
        for name, scanner in self._scanners.items():
            try:
                capabilities[name] = await scanner.check_availability()
                capabilities[name]["type"] = scanner.scanner_type.value
            except Exception as e:
                logger.error("Failed to check scanner availability", scanner_name=name, error=str(e))
                capabilities[name] = {
                    "available": False,
                    "status": "ERROR",
                    "error": str(e),
                    "type": scanner.scanner_type.value,
                }
        return capabilities


# Global registry instance
registry = ScannerRegistry()
