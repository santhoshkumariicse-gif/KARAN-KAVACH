import asyncio
import datetime
import shutil
from typing import Any
from urllib.parse import urlparse

from tools.enums import ScannerType
from tools.interfaces import SecurityScanner
from tools.models import ScanContext, ScannerError, ScannerMetadata, ScanResult, ScanTarget


class ZAPAdapter(SecurityScanner):
    @property
    def scanner_name(self) -> str:
        return "zap"

    @property
    def scanner_type(self) -> ScannerType:
        return ScannerType.DAST

    async def check_availability(self) -> dict[str, Any]:
        # ZAP CLI or packaged executable check
        path = shutil.which("zap.sh") or shutil.which("zap-cli")
        if not path:
            return {"available": False, "status": "NOT_AVAILABLE", "error": "ZAP binary not found"}
        return {"available": True, "status": "READY", "version": "unknown"}

    def _is_target_authorized(self, target_url: str) -> bool:
        """Strict validation of target URL to prevent arbitrary scanning."""
        try:
            parsed = urlparse(target_url)
            # Only allow localhost or explicitly authorized domains for Kavach competition
            allowed_hosts = ["localhost", "127.0.0.1", "sandbox.local"]
            if parsed.hostname not in allowed_hosts:
                return False
            if parsed.scheme not in ["http", "https"]:
                return False
            return True
        except Exception:
            return False

    async def scan(self, target: ScanTarget, context: ScanContext) -> ScanResult:
        started_at = datetime.datetime.now(datetime.UTC)
        metadata = ScannerMetadata(scanner_name=self.scanner_name, scanner_type=self.scanner_type)
        
        # Simulate check availability for the placeholder implementation
        availability = await self.check_availability()
        if not availability["available"]:
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNAVAILABLE", message="ZAP is not available.")],
            )
            
        if not self._is_target_authorized(target.target_path):
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNAUTHORIZED_TARGET", message="Target URL is not authorized for DAST scanning.")],
            )

        # Placeholder for actual ZAP invocation via safe subprocess
        # cmd = ["zap-cli", "quick-scan", "--spider", "-f", "json", target.target_path]
        
        # For Phase 2, we return a successful empty result if ZAP runs
        completed_at = datetime.datetime.now(datetime.UTC)
        duration = (completed_at - started_at).total_seconds()
        
        return ScanResult(
            metadata=metadata,
            target=target,
            status="SUCCESS",
            findings=[],
            execution_duration_seconds=duration,
            started_at=started_at,
            completed_at=completed_at,
        )
