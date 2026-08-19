# Architecture

## Phase 0 & 1 Design

The foundation is built on Python 3.12, FastAPI, and Pydantic v2. It follows a modular architecture using Dependency Injection (Protocol-based interfaces).

### Core Components

*   `apps/`: Contains runnable applications, primarily the FastAPI app (`api/`).
*   `configs/`: Environment-based settings using `pydantic-settings`.
*   `core/`: Contains the foundational logic and abstract interfaces for future components:
    *   `orchestrator/`: Will coordinate the entire workflow.
    *   `reasoner/`: Will interface with LLMs for analysis.
    *   `validation/`: Will interface with sandboxed testing.
    *   `patching/`: Will handle patch generation.
    *   `regression/`: Will handle regression testing.
    *   `evidence/`: Contains the canonical `SecurityFinding` domain models.
*   `security/`: Contains adapters and interfaces for various scanners (SAST, DAST, etc.).

## Future Extensibility

The system is designed so that the orchestrator relies strictly on interfaces (e.g., `SecurityScanner`). This allows plugging in new tools (like Semgrep or Trivy) without modifying the core logic.
