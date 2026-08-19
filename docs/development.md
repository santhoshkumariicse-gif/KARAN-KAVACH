# Development Guide

## Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate

# Install dependencies and dev tools
pip install -e .[dev]
```

## Quality Gates

Before committing, ensure the following pass:

```bash
# 1. Formatting and linting
ruff check .

# 2. Type checking
mypy .

# 3. Unit and integration tests
pytest tests/ -v --cov=kavach_x --cov-report=term-missing
```

## Configuration

Copy `.env.example` to `.env` and modify as needed. Secrets must never be committed to Git.
