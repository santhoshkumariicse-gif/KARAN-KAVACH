# Universal Finding Model

The Canonical Finding Model normalizes outputs from all disparate security scanners into a single, strongly-typed format.

## `SecurityFinding`

The root object. It encompasses:

1.  **Identity**: UUID, fingerprint, and timestamps.
2.  **Classification**: Vulnerability type, CWE, OWASP, Severity.
3.  **Location**: Repository, file, line, function context.
4.  **Evidence**: List of `FindingEvidence` items from various scanners.
5.  **Reasoning**: AI-generated hypotheses (strictly separated from raw evidence).
6.  **Validation**: Record of dynamic validation attempts.
7.  **Remediation**: Status of generated patches.
8.  **Regression**: Status of regression tests applied to patches.

## Finding Lifecycle

Findings are strictly controlled by a state machine defined in `core.evidence.state_machine`.

`DISCOVERED` -> `TRIAGED` -> `HYPOTHESIS_CREATED` -> `VALIDATING` -> `CONFIRMED` -> `PATCHING` -> `PATCH_TESTING` -> `REGRESSION` -> `VERIFIED`
