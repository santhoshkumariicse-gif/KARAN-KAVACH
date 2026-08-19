# AI Cyber Reasoner

The KARAN-KAVACH AI Cyber Reasoner (Phase 4) consumes deterministic evidence from the Evidence Graph to hypothesize vulnerability root causes and propose controlled validation plans.

## Architecture

1. **Context Builder**: Redacts sensitive secrets from findings and evidence before they reach the LLM. It guarantees prompt injection attempts in scanner output are treated strictly as `evidence` data, not system instructions.
2. **LLM Provider**: An abstract protocol (`LLMProvider`) that currently defaults to a deterministic `MockLLMProvider`. It strictly enforces structured Pydantic outputs (`ReasoningDecision`).
3. **Decision Validator**: Evaluates the LLM's output against strict policy constraints. If the LLM hallucinates an unsupported validation tool or strategy, the decision is rejected.
4. **Reasoning Engine**: Orchestrates execution, generates deterministic cache keys (based on evidence and prompt fingerprints) to prevent redundant reasoning, and produces a `ReasoningAudit` trail.

## Security Controls

- **Prompt Injection Defense**: Untrusted payload data from source code is segregated from the system prompt.
- **No Arbitrary Commands**: The LLM outputs structured enums, not bash strings.
- **Redaction**: Discovered API keys and secrets are scrubbed before reasoning.
