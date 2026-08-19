# Operator Console

The KARAN-KAVACH Operator Console (Phase 9) is the primary user interface for Security Engineers and SOC Analysts interacting with the platform.

## Architecture

- **Backend**: FastAPI serving static files from `/` and exposing the `SecurityJob` management REST APIs under `/api/v1/jobs`.
- **Frontend**: A highly optimized, framework-less Single Page Application (HTML/CSS/JS) designed for maximum performance and observability.
- **Real-time Pipeline**: The dashboard subscribes to `/api/v1/jobs/{id}/stream` using Server-Sent Events (SSE). As the backend Orchestrator transitions job states, the frontend Pipeline visualization dynamically updates.

## Design

The UI utilizes a dark-mode, premium aesthetic (`Inter` font, subtle borders, stark contrast for actionable statuses) to minimize eye strain during extended SOC monitoring. 
It intentionally avoids heavy animations to ensure the interface remains "information dense" and professional.
