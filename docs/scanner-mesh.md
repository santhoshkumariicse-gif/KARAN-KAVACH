# Scanner Mesh

KARAN-KAVACH employs a pluggable Scanner Mesh designed to standardize findings from multiple disparate security tools.

## Architecture

The `ScannerManager` orchestrates the execution of multiple scanners defined in the `ScannerRegistry`.

### Supported Adapters

- **Semgrep (SAST)**: Extracts static analysis vulnerabilities, mapping severity and CWEs.
- **Trivy (Dependency/SBOM)**: Maps package vulnerabilities, identifying installed and fixed versions.
- **Gitleaks (Secrets)**: Identifies hardcoded secrets and **immediately redacts** the sensitive payload before it enters the KARAN-KAVACH data model.
- **ZAP (DAST)**: Validates target URLs strictly against an allowlist before execution.
- **Fuzzer (Sandbox)**: A placeholder for future controlled fuzzing limits.

## Execution Model

- **Safe Subprocess**: All adapters execute tools using strict subprocess array arguments, never `shell=True`.
- **Bounded Concurrency**: Scanners execute concurrently but are limited by a configurable semaphore.
- **Timeouts**: Individual scanner invocations are strictly capped by a timeout limit.
- **Availability Check**: Scanners verify their host binary availability dynamically; missing tools fail safely.
