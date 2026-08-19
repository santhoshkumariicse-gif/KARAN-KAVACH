import asyncio
import datetime
import time
from typing import Any

import structlog

from tools.models import ScanContext, ScannerError, ScanResult, ScanTarget
from tools.registry import ScannerRegistry

logger = structlog.get_logger(__name__)


class ScannerManager:
    """Manages execution of multiple security scanners."""

    def __init__(self, registry: ScannerRegistry) -> None:
        self.registry = registry
        # Bounded concurrency
        self._semaphore = asyncio.Semaphore(5)

    async def _run_scanner_with_timeout(
        self,
        scanner_name: str,
        target: ScanTarget,
        context: ScanContext,
    ) -> ScanResult | None:
        """Run a single scanner with bounded concurrency and timeout."""
        scanner = self.registry.get(scanner_name)
        if not scanner:
            logger.error("Scanner not found", scanner_name=scanner_name, correlation_id=context.correlation_id)
            return None

        # Check availability
        try:
            availability = await scanner.check_availability()
            if not availability.get("available", False):
                logger.info(
                    "Scanner unavailable, skipping",
                    scanner_name=scanner_name,
                    correlation_id=context.correlation_id,
                )
                return None
        except Exception as e:
            logger.error(
                "Error checking scanner availability",
                scanner_name=scanner_name,
                error=str(e),
                correlation_id=context.correlation_id,
            )
            return None

        logger.info("SCANNER_STARTED", scanner=scanner_name, job_id=context.job_id, correlation_id=context.correlation_id)
        start_time = time.perf_counter()

        async with self._semaphore:
            try:
                # Enforce timeout at the manager level as well
                result = await asyncio.wait_for(
                    scanner.scan(target, context),
                    timeout=context.execution_timeout_seconds,
                )
                
                duration = time.perf_counter() - start_time
                logger.info(
                    "SCANNER_COMPLETED",
                    scanner=scanner_name,
                    status=result.status,
                    findings_count=len(result.findings),
                    duration_seconds=round(duration, 2),
                    job_id=context.job_id,
                    correlation_id=context.correlation_id,
                )
                return result

            except asyncio.TimeoutError:
                duration = time.perf_counter() - start_time
                logger.error(
                    "SCANNER_FAILED",
                    scanner=scanner_name,
                    reason="TIMEOUT",
                    duration_seconds=round(duration, 2),
                    job_id=context.job_id,
                    correlation_id=context.correlation_id,
                )
                return ScanResult(
                    metadata={"scanner_name": scanner_name, "scanner_type": scanner.scanner_type},
                    target=target,
                    status="TIMEOUT",
                    errors=[ScannerError(code="TIMEOUT", message=f"Scanner {scanner_name} timed out.")],
                    execution_duration_seconds=duration,
                )
            except Exception as e:
                duration = time.perf_counter() - start_time
                logger.exception(
                    "SCANNER_FAILED",
                    scanner=scanner_name,
                    error=str(e),
                    duration_seconds=round(duration, 2),
                    job_id=context.job_id,
                    correlation_id=context.correlation_id,
                )
                return ScanResult(
                    metadata={"scanner_name": scanner_name, "scanner_type": scanner.scanner_type},
                    target=target,
                    status="FAILED",
                    errors=[ScannerError(code="EXECUTION_ERROR", message=str(e))],
                    execution_duration_seconds=duration,
                )

    async def execute_scan(
        self,
        target: ScanTarget,
        context: ScanContext,
        enabled_scanners: list[str] | None = None,
    ) -> list[ScanResult]:
        """
        Execute multiple scanners concurrently against a target.
        
        Args:
            target: The target to scan.
            context: Execution context (job id, timeout).
            enabled_scanners: Optional list of scanner names to run. If None, runs all available.
            
        Returns:
            List of ScanResult objects.
        """
        logger.info(
            "SCAN_STARTED",
            target=target.target_path,
            job_id=context.job_id,
            correlation_id=context.correlation_id,
        )
        scan_start_time = time.perf_counter()

        if enabled_scanners is None:
            enabled_scanners = [s.scanner_name for s in self.registry.list_scanners()]

        tasks = [
            self._run_scanner_with_timeout(name, target, context)
            for name in enabled_scanners
        ]

        # Run all selected scanners concurrently
        results_with_nones = await asyncio.gather(*tasks)
        
        # Filter out None results (from unavailable or non-existent scanners)
        valid_results = [r for r in results_with_nones if r is not None]

        total_duration = time.perf_counter() - scan_start_time
        logger.info(
            "SCAN_COMPLETED",
            target=target.target_path,
            total_scanners_run=len(valid_results),
            total_duration_seconds=round(total_duration, 2),
            job_id=context.job_id,
            correlation_id=context.correlation_id,
        )

        return valid_results
