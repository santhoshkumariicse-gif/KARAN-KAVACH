# Controlled Validation

The Controlled Validation engine (Phase 5) is the enforcement layer that takes an AI validation plan and executes it deterministically against an authorized target.

## Architecture

1. **Validation Planner**: Maps an AI `ReasoningDecision` to a concrete `ValidationRequest`.
2. **Policy Engine**: Evaluates the `ValidationRequest`. It strictly enforces:
    - **Target Allowlist**: Rejects targets not matching `localhost`, `127.0.0.1`, or `sandbox.local`.
    - **Tool Allowlist**: Rejects unauthorized tools (e.g. restricts to DAST, SECRET, etc.).
    - **Resource Limits**: Enforces hard caps on `timeout_seconds` and `max_memory_mb`, overriding the request if necessary.
3. **Sandbox Provider**: The isolated execution environment (`SandboxProvider`). Currently implemented as a Mock for testing, but abstracts future Docker-in-Docker isolation.
4. **Executor**: Triggers the sandbox, gathers `ValidationObservation`s, determines the definitive truth (CONFIRMED/REJECTED), and generates new `FindingEvidence` appended back to the Evidence Graph.

## Key Principle

**The System determines truth, not the AI.**

If the LLM hypothesizes an SQL Injection with 99% confidence, but the Validation Sandbox fails to reproduce the expected behavior within authorized limits, the finding is marked `REJECTED` or `INCONCLUSIVE`.
