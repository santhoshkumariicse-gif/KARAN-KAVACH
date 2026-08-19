# KARAN-KAVACH

Autonomous cyber-reasoning and self-healing security platform.

## Overview

KARAN-KAVACH is a next-generation security platform designed to automatically discover, analyze, validate, and remediate security vulnerabilities in authorized software targets. 

**This repository currently contains Phase 0 (Enterprise Foundation) and Phase 1 (Universal Finding Model).**
Advanced AI reasoning, autonomous patching, and active exploitation are intentionally *not* implemented in this phase.

## Documentation

- [Architecture](docs/architecture.md)
- [Security Model](docs/security-model.md)
- [Development Guide](docs/development.md)
- [Finding Model](docs/finding-model.md)

## Quick Start (Development)

1. Clone the repository
2. Create environment: `python -m venv venv && source venv/bin/activate`
3. Install dependencies: `pip install -e .[dev]`
4. Run tests: `pytest tests/`
5. Run server: `uvicorn apps.api.main:app --reload`

Alternatively, use Docker:
```bash
docker-compose up --build
```
