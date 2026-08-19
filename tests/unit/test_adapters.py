import pytest

from core.evidence.enums import Severity
from tools.adapters.fuzzer import FuzzerAdapter
from tools.adapters.gitleaks import GitleaksAdapter
from tools.adapters.semgrep import SemgrepAdapter
from tools.adapters.trivy import TrivyAdapter
from tools.adapters.zap import ZAPAdapter


@pytest.mark.asyncio
async def test_semgrep_adapter_availability():
    adapter = SemgrepAdapter()
    assert adapter.scanner_name == "semgrep"
    result = await adapter.check_availability()
    assert "available" in result


@pytest.mark.asyncio
async def test_gitleaks_redaction():
    adapter = GitleaksAdapter()
    assert adapter._redact_secret("") == ""
    assert adapter._redact_secret("123") == "***"
    assert adapter._redact_secret("my_super_secret_token") == "my*****************en"


@pytest.mark.asyncio
async def test_trivy_severity_mapping():
    adapter = TrivyAdapter()
    assert adapter._map_severity("CRITICAL") == Severity.CRITICAL
    assert adapter._map_severity("UNKNOWN") == Severity.INFO
    assert adapter._map_severity("NOT_A_REAL_SEVERITY") == Severity.INFO


@pytest.mark.asyncio
async def test_zap_target_validation():
    adapter = ZAPAdapter()
    assert adapter._is_target_authorized("http://localhost:8000") is True
    assert adapter._is_target_authorized("https://127.0.0.1") is True
    assert adapter._is_target_authorized("http://sandbox.local/api") is True
    assert adapter._is_target_authorized("https://google.com") is False
    assert adapter._is_target_authorized("invalid-url") is False


@pytest.mark.asyncio
async def test_fuzzer_adapter_availability():
    adapter = FuzzerAdapter()
    result = await adapter.check_availability()
    # Fuzzer is expected to be unavailable in basic setup
    assert result["available"] is False
