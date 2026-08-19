import argparse
import asyncio
import uuid

import structlog

from core.evidence.correlation import EvidenceCorrelator
from core.evidence.graph import EvidenceGraph
from core.evidence.repository import InMemoryEvidenceRepository
from core.logging import setup_logging
from tools.adapters.fuzzer import FuzzerAdapter
from tools.adapters.gitleaks import GitleaksAdapter
from tools.adapters.semgrep import SemgrepAdapter
from tools.adapters.trivy import TrivyAdapter
from tools.adapters.zap import ZAPAdapter
from tools.manager import ScannerManager
from tools.models import ScanContext, ScanTarget
from tools.registry import registry

setup_logging()
logger = structlog.get_logger(__name__)


async def cmd_scanners_list():
    scanners = registry.list_scanners()
    for s in scanners:
        print(f"- {s.scanner_name} ({s.scanner_type.value})")


async def cmd_scanners_health():
    capabilities = await registry.discover_capabilities()
    for name, status in capabilities.items():
        print(f"{name}: {'AVAILABLE' if status.get('available') else 'NOT AVAILABLE'} - {status.get('version', status.get('error'))}")


async def cmd_scan(target_path: str):
    manager = ScannerManager(registry)
    repo = InMemoryEvidenceRepository()
    correlator = EvidenceCorrelator()
    graph = EvidenceGraph(repository=repo, correlator=correlator)
    
    target = ScanTarget(target_path=target_path)
    context = ScanContext(job_id=str(uuid.uuid4()), correlation_id=str(uuid.uuid4()))
    
    print(f"Starting scan against {target_path} (Job ID: {context.job_id})")
    results = await manager.execute_scan(target, context)
    
    for result in results:
        print(f"\nScanner: {result.metadata.scanner_name}")
        print(f"Status: {result.status}")
        for error in result.errors:
            print(f"  Error: {error.code} - {error.message}")
        for finding in result.findings:
            await graph.add_finding(finding)
            
    # Print unified findings
    print("\n--- Consolidated Findings ---")
    findings = await repo.list()
    for f in findings:
        print(f"[{f.classification.severity.value}] {f.classification.vulnerability_type} at {f.location.file}:{f.location.line}")
        print(f"  Evidences: {len(f.evidence)}")


def main():
    parser = argparse.ArgumentParser(description="KARAN-KAVACH CLI")
    subparsers = parser.add_subparsers(dest="command")

    scanners_parser = subparsers.add_parser("scanners")
    scanners_subparsers = scanners_parser.add_subparsers(dest="subcommand")
    scanners_subparsers.add_parser("list")
    scanners_subparsers.add_parser("health")

    scan_parser = subparsers.add_parser("scan")
    scan_parser.add_argument("--target", required=True, help="Target path to scan")
    
    # Reason
    reason_parser = subparsers.add_parser("reason")
    reason_parser.add_argument("finding_id", help="ID of the finding to analyze")
    
    # Validate
    validate_parser = subparsers.add_parser("validate")
    validate_subparsers = validate_parser.add_subparsers(dest="subcommand")
    
    plan_parser = validate_subparsers.add_parser("plan")
    plan_parser.add_argument("finding_id")
    
    exec_parser = validate_subparsers.add_parser("execute")
    exec_parser.add_argument("request_id")
    
    # Patch
    patch_parser = subparsers.add_parser("patch")
    patch_subparsers = patch_parser.add_subparsers(dest="subcommand")
    
    patch_create = patch_subparsers.add_parser("create")
    patch_create.add_argument("finding_id")
    
    # Proof
    proof_parser = subparsers.add_parser("proof")
    proof_subparsers = proof_parser.add_subparsers(dest="subcommand")
    
    proof_show = proof_subparsers.add_parser("show")
    proof_show.add_argument("finding_id")

    # Register adapters
    registry.register(SemgrepAdapter())
    registry.register(ZAPAdapter())
    registry.register(TrivyAdapter())
    registry.register(GitleaksAdapter())
    registry.register(FuzzerAdapter())

    args = parser.parse_args()

    if args.command == "scanners":
        if args.subcommand == "list":
            asyncio.run(cmd_scanners_list())
        elif args.subcommand == "health":
            asyncio.run(cmd_scanners_health())
    elif args.command == "scan":
        asyncio.run(cmd_scan(args.target))
    else:
        parser.print_help()


@cli.command()
def demo():
    """Run a deterministic, offline defence simulation."""
    from cli.demo import demo_main
    demo_main()

if __name__ == "__main__":
    cli()
