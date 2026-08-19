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


class GitleaksAdapter(SecurityScanner):
    @property
    def scanner_name(self) -> str:
        return "gitleaks"

    @property
    def scanner_type(self) -> ScannerType:
        return ScannerType.SECRET

    async def check_availability(self) -> dict[str, Any]:
        path = shutil.which("gitleaks")
        if not path:
            return {"available": False, "status": "NOT_AVAILABLE", "error": "gitleaks binary not found"}
            
        try:
            process = await asyncio.create_subprocess_exec(
                "gitleaks", "version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await process.communicate()
            if process.returncode == 0:
                version = stdout.decode().strip()
                return {"available": True, "status": "READY", "version": version}
            return {"available": False, "status": "ERROR", "error": "gitleaks check failed"}
        except Exception as e:
            return {"available": False, "status": "ERROR", "error": str(e)}

    def _redact_secret(self, secret: str) -> str:
        """Redact a secret string to prevent exposure."""
        if not secret:
            return ""
        if len(secret) <= 4:
            return "*" * len(secret)
        return secret[:2] + "*" * (len(secret) - 4) + secret[-2:]

    async def scan(self, target: ScanTarget, context: ScanContext) -> ScanResult:
        started_at = datetime.datetime.now(datetime.UTC)
        metadata = ScannerMetadata(scanner_name=self.scanner_name, scanner_type=self.scanner_type)
        
        availability = await self.check_availability()
        if not availability["available"]:
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNAVAILABLE", message="Gitleaks is not available.")],
            )
            
        metadata.version = availability.get("version")

        # Gitleaks outputs JSON to a report file. We'll use a temporary file or stdout
        cmd = ["gitleaks", "detect", "--no-git", "--source", target.target_path, "--report-path", "/dev/stdout", "--report-format", "json"]

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            stdout, stderr = await process.communicate()
            completed_at = datetime.datetime.now(datetime.UTC)
            duration = (completed_at - started_at).total_seconds()
            
            # Gitleaks exit codes: 0 (no leaks), 1 (leaks found), >1 (error)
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

            if not stdout.strip():
                # No findings output
                output = []
            else:
                try:
                    output = json.loads(stdout.decode())
                except json.JSONDecodeError as e:
                    return ScanResult(
                        metadata=metadata,
                        target=target,
                        status="FAILED",
                        errors=[ScannerError(code="PARSE_ERROR", message=f"Failed to parse Gitleaks JSON: {e}")],
                        execution_duration_seconds=duration,
                        started_at=started_at,
                        completed_at=completed_at,
                    )

            findings = []
            for item in output:
                rule_id = item.get("RuleID", "unknown_secret")
                file_path = item.get("File", "")
                start_line = item.get("StartLine", 0)
                fingerprint = item.get("Fingerprint", f"{rule_id}:{file_path}:{start_line}")
                
                # REDACT THE SECRET IMMEDIATELY
                raw_secret = item.get("Secret", "")
                redacted_secret = self._redact_secret(raw_secret)
                
                finding = SecurityFinding(
                    identity=FindingIdentity(fingerprint=fingerprint),
                    classification=FindingClassification(
                        vulnerability_type=rule_id,
                        severity=Severity.CRITICAL, # Secrets are usually critical
                    ),
                    location=FindingLocation(
                        repository=target.target_path,
                        file=file_path,
                        line=start_line,
                    )
                )
                
                evidence = FindingEvidence(
                    source=self.scanner_name,
                    evidence_type=EvidenceType.SECRET_SCAN,
                    summary=f"Discovered secret matching rule {rule_id}",
                    normalized_evidence={
                        "rule_id": rule_id,
                        "redacted_secret": redacted_secret,
                        "match": self._redact_secret(item.get("Match", ""))
                    },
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
