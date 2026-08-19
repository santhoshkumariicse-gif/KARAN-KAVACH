# Autonomous Orchestrator

The Orchestrator (Phase 8) is the central nervous system of KARAN-KAVACH. It coordinates the execution of all discrete security engines (Scanners, Evidence Correlator, AI Reasoner, Validation Sandbox, Patch Engine, and Regression Prover) into a cohesive, automated workflow.

## Architecture

1. **State Machine**: A strict finite state machine dictates the security lifecycle. A `SecurityJob` progresses linearly through states (`SCANNING -> ANALYZING -> REASONING -> VALIDATING -> PATCHING -> REGRESSION -> VERIFYING -> COMPLETED`). It is physically impossible to skip the validation or reasoning phases.
2. **Immutable Event Store**: Every state transition and major action generates an immutable `JobEvent`. These are append-only.
3. **Orchestrator Engine**: The central coordination layer that manages the execution queue and dispatches commands to the respective domain engines.

## Constraints

- The Orchestrator does **not** execute shell commands. It calls Python API boundaries (e.g. `ValidationExecutor`, `RemediationEngine`).
- The Orchestrator is purely deterministic. The LLM has no control over the orchestrator's state or transitions.
- Idempotency is supported (sending a transition to the same state is a no-op).
