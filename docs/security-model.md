# Security Model

## Operational Scope

KARAN-KAVACH is designed to operate **only against explicitly authorized software**, controlled test environments, and isolated sandboxes. 

**It will NEVER implement uncontrolled autonomous attacks against arbitrary external systems.**

## Built-in Protections (Phase 0/1)

*   **Docker Security**: The Dockerfile is configured to run as a non-root user with minimal dependencies.
*   **Structured Logging**: Prevents accidental leakage of secrets. Correlation IDs trace requests without exposing sensitive PII.
*   **State Machine Enforcement**: Security findings must transition through strict state paths (e.g., `DISCOVERED` -> `TRIAGED` -> `HYPOTHESIS_CREATED`), preventing arbitrary status modification.
*   **Input Validation**: Strict Pydantic v2 validation on all data models.
*   **No Unrestricted Execution**: The system does not currently execute any arbitrary shell commands based on user input.

## Future Phases

Later phases will implement strict sandbox controls for dynamic validation and patching, ensuring execution isolation.
