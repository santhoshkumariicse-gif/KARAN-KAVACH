from typing import Any

from fastapi import APIRouter

from tools.registry import registry

router = APIRouter(prefix="/scanners", tags=["Scanners"])


@router.get("")
async def list_scanners() -> list[dict[str, str]]:
    """List all registered scanners."""
    return [{"name": s.scanner_name, "type": s.scanner_type.value} for s in registry.list_scanners()]


@router.get("/health")
async def scanner_health() -> dict[str, dict[str, Any]]:
    """Check availability capabilities of all scanners."""
    return await registry.discover_capabilities()
