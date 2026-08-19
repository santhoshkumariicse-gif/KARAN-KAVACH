import asyncio
import datetime
import json
import shutil
from typing import Any

from core.evidence.enums import EvidenceType, Severity
from core.evidence.models import (
    FindingClassification,
    FindingEvidence,
    FindingIdentity,
    FindingLocation,
    SecurityFinding,
)
from tools.enums import ScannerType
from tools.interfaces import SecurityScanner
from tools.models import ScanContext, ScannerError, ScannerMetadata, ScanResult, ScanTarget


class SemgrepAdapter(SecurityScanner):
    @property
    def scanner_name(self) -> str:
        return "semgrep"

    @property
    def scanner_type(self) -> ScannerType:
        return ScannerType.SAST

    async def check_availability(self) -> dict[str, Any]:
        path = shutil.which("semgrep")
        if not path:
            return {"available": False, "status": "NOT_AVAILABLE", "error": "semgrep binary not found"}
            
        try:
            # Safe subprocess execution without shell=True
            process = await asyncio.create_subprocess_exec(
                "semgrep", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await process.communicate()
            if process.returncode == 0:
                version = stdout.decode().strip()
                return {"available": True, "status": "READY", "version": version}
            return {"available": False, "status": "ERROR", "error": "semgrep check failed"}
        except Exception as e:
            return {"available": False, "status": "ERROR", "error": str(e)}

    def _map_severity(self, semgrep_severity: str) -> Severity:
        semgrep_severity = semgrep_severity.upper()
        if semgrep_severity == "ERROR":
            return Severity.HIGH
        elif semgrep_severity == "WARNING":
            return Severity.MEDIUM
        return Severity.INFO

    async def scan(self, target: ScanTarget, context: ScanContext) -> ScanResult:
        started_at = datetime.datetime.now(datetime.UTC)
        metadata = ScannerMetadata(scanner_name=self.scanner_name, scanner_type=self.scanner_type)
        
        availability = await self.check_availability()
        if not availability["available"]:
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNAVAILABLE", message="Semgrep is not available.")],
            )
            
        metadata.version = availability.get("version")

        # Construct safe command array
        # e.g., semgrep scan --json --quiet target_path
        cmd = ["semgrep", "scan", "--json", "--quiet"]
        
        # Add exclusions safely
        for exclude in target.exclude_paths:
            cmd.extend(["--exclude", exclude])
            
        cmd.append(target.target_path)

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            stdout, stderr = await process.communicate()
            completed_at = datetime.datetime.now(datetime.UTC)
            duration = (completed_at - started_at).total_seconds()
            
            # Semgrep exit codes: 0 (success, no findings), 1 (findings), >1 (error)
            if process.returncode not in (0, 1):
                return ScanResult(
                    metadata=metadata,
                    target=target,
                    status="FAILED",
                    errors=[ScannerError(code="EXECUTION_FAILED", message=stderr.decode())],
                    execution_duration_seconds=duration,
                    started_at=started_at,
                    completed_at=completed_at,
                )

            # Parse JSON
            try:
                output = json.loads(stdout.decode())
            except json.JSONDecodeError as e:
                return ScanResult(
                    metadata=metadata,
                    target=target,
                    status="FAILED",
                    errors=[ScannerError(code="PARSE_ERROR", message=f"Failed to parse Semgrep JSON: {e}")],
                    execution_duration_seconds=duration,
                    started_at=started_at,
                    completed_at=completed_at,
                )

            findings = []
            for item in output.get("results", []):
                rule_id = item.get("check_id", "unknown_rule")
                path = item.get("path", "")
                start = item.get("start", {})
                message = item.get("extra", {}).get("message", "No message provided")
                severity = self._map_severity(item.get("extra", {}).get("severity", "INFO"))
                cwe = item.get("extra", {}).get("metadata", {}).get("cwe", [None])[0]

                # Fingerprint using stable fields
                fingerprint = f"{self.scanner_name}:{rule_id}:{path}:{start.get('line', 0)}"
                
                finding = SecurityFinding(
                    identity=FindingIdentity(fingerprint=fingerprint),
                    classification=FindingClassification(
                        vulnerability_type=rule_id,
                        cwe=cwe if isinstance(cwe, str) else str(cwe) if cwe else None,
                        severity=severity,
                    ),
                    location=FindingLocation(
                        repository=target.target_path,
                        file=path,
                        line=start.get("line"),
                        column=start.get("col"),
                    )
                )
                
                evidence = FindingEvidence(
                    source=self.scanner_name,
                    evidence_type=EvidenceType.STATIC_ANALYSIS,
                    summary=message,
                    normalized_evidence=item,
                )
                finding.add_evidence(evidence)
                findings.append(finding)

            return ScanResult(
                metadata=metadata,
                target=target,
                status="SUCCESS",
                findings=findings,
                execution_duration_seconds=duration,
                started_at=started_at,
                completed_at=completed_at,
            )

        except Exception as e:
            completed_at = datetime.datetime.now(datetime.UTC)
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNEXPECTED_ERROR", message=str(e))],
                execution_duration_seconds=(completed_at - started_at).total_seconds(),
                started_at=started_at,
                completed_at=completed_at,
            )
