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


class TrivyAdapter(SecurityScanner):
    @property
    def scanner_name(self) -> str:
        return "trivy"

    @property
    def scanner_type(self) -> ScannerType:
        return ScannerType.DEPENDENCY

    async def check_availability(self) -> dict[str, Any]:
        path = shutil.which("trivy")
        if not path:
            return {"available": False, "status": "NOT_AVAILABLE", "error": "trivy binary not found"}
            
        try:
            process = await asyncio.create_subprocess_exec(
                "trivy", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await process.communicate()
            if process.returncode == 0:
                version = stdout.decode().splitlines()[0].strip()
                return {"available": True, "status": "READY", "version": version}
            return {"available": False, "status": "ERROR", "error": "trivy check failed"}
        except Exception as e:
            return {"available": False, "status": "ERROR", "error": str(e)}

    def _map_severity(self, severity_str: str) -> Severity:
        severity_map = {
            "CRITICAL": Severity.CRITICAL,
            "HIGH": Severity.HIGH,
            "MEDIUM": Severity.MEDIUM,
            "LOW": Severity.LOW,
            "UNKNOWN": Severity.INFO,
        }
        return severity_map.get(severity_str.upper(), Severity.INFO)

    async def scan(self, target: ScanTarget, context: ScanContext) -> ScanResult:
        started_at = datetime.datetime.now(datetime.UTC)
        metadata = ScannerMetadata(scanner_name=self.scanner_name, scanner_type=self.scanner_type)
        
        availability = await self.check_availability()
        if not availability["available"]:
            return ScanResult(
                metadata=metadata,
                target=target,
                status="FAILED",
                errors=[ScannerError(code="UNAVAILABLE", message="Trivy is not available.")],
            )
            
        metadata.version = availability.get("version")

        # Command: trivy fs --format json --quiet <target>
        cmd = ["trivy", "fs", "--format", "json", "--quiet", target.target_path]

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            stdout, stderr = await process.communicate()
            completed_at = datetime.datetime.now(datetime.UTC)
            duration = (completed_at - started_at).total_seconds()
            
            if process.returncode != 0:
                return ScanResult(
                    metadata=metadata,
                    target=target,
                    status="FAILED",
                    errors=[ScannerError(code="EXECUTION_FAILED", message=stderr.decode())],
                    execution_duration_seconds=duration,
                    started_at=started_at,
                    completed_at=completed_at,
                )

            try:
                output = json.loads(stdout.decode())
            except json.JSONDecodeError as e:
                return ScanResult(
                    metadata=metadata,
                    target=target,
                    status="FAILED",
                    errors=[ScannerError(code="PARSE_ERROR", message=f"Failed to parse Trivy JSON: {e}")],
                    execution_duration_seconds=duration,
                    started_at=started_at,
                    completed_at=completed_at,
                )

            findings = []
            for result in output.get("Results", []):
                target_file = result.get("Target", "")
                
                for vuln in result.get("Vulnerabilities", []):
                    vuln_id = vuln.get("VulnerabilityID", "unknown")
                    pkg_name = vuln.get("PkgName", "")
                    pkg_version = vuln.get("InstalledVersion", "")
                    fixed_version = vuln.get("FixedVersion", "")
                    severity = self._map_severity(vuln.get("Severity", "UNKNOWN"))
                    title = vuln.get("Title", f"{pkg_name} vulnerability")
                    
                    fingerprint = f"{self.scanner_name}:{vuln_id}:{pkg_name}"
                    
                    finding = SecurityFinding(
                        identity=FindingIdentity(fingerprint=fingerprint),
                        classification=FindingClassification(
                            vulnerability_type=vuln_id,
                            severity=severity,
                        ),
                        location=FindingLocation(
                            repository=target.target_path,
                            file=target_file,
                            module=pkg_name,
                        )
                    )
                    
                    summary = f"Package {pkg_name} ({pkg_version}) is vulnerable to {vuln_id}. Fixed in: {fixed_version}"
                    evidence = FindingEvidence(
                        source=self.scanner_name,
                        evidence_type=EvidenceType.DEPENDENCY_ANALYSIS,
                        summary=summary,
                        normalized_evidence={
                            "pkg_name": pkg_name,
                            "installed_version": pkg_version,
                            "fixed_version": fixed_version,
                            "title": title,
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
