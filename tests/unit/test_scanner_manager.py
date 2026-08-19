import uuid
import pytest

from tools.manager import ScannerManager
from tools.models import ScanContext, ScanTarget
from tools.registry import ScannerRegistry
from tools.adapters.fuzzer import FuzzerAdapter


@pytest.mark.asyncio
async def test_scanner_manager_unavailable_scanner():
    registry = ScannerRegistry()
    registry.register(FuzzerAdapter())  # Fuzzer returns available=False
    manager = ScannerManager(registry)
    
    target = ScanTarget(target_path="/test")
    context = ScanContext(job_id=str(uuid.uuid4()), correlation_id=str(uuid.uuid4()))
    
    results = await manager.execute_scan(target, context)
    # The manager filters out None results which come from unavailable scanners
    assert len(results) == 0


@pytest.mark.asyncio
async def test_scanner_manager_unknown_scanner():
    registry = ScannerRegistry()
    manager = ScannerManager(registry)
    
    target = ScanTarget(target_path="/test")
    context = ScanContext(job_id=str(uuid.uuid4()), correlation_id=str(uuid.uuid4()))
    
    # Explicitly request a scanner that isn't registered
    results = await manager.execute_scan(target, context, enabled_scanners=["unknown_scanner"])
    assert len(results) == 0
