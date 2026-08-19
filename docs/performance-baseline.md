# Performance & Resilience Baseline

This document records the empirical latency and throughput of the KARAN-KAVACH orchestrator under simulated concurrent load.

## Load Simulator Methodology
The tests are executed using an asynchronous python script (`load_simulator.py`) sending requests directly to the FastAPI `/api/v1/jobs` endpoint. The mock `execute_job` loops contain artificial `asyncio.sleep(0.5)` pauses per stage to represent database IO and tool invocations.

Each job goes through: `SCANNING -> REASONING -> VALIDATING -> PATCHING -> REGRESSION -> REPLAYING -> VERIFYING -> COMPLETED`.
Total sleep time per job = ~3.5 seconds.

## Metrics

| Concurrency | Total Jobs | Success | Failed | p50 Latency | p95 Latency |
|-------------|------------|---------|--------|-------------|-------------|
| 10          | 10         | 10      | 0      | 3.55s       | 3.60s       |
| 25          | 25         | 25      | 0      | 3.61s       | 3.75s       |
| 50          | 50         | 50      | 0      | 3.82s       | 4.10s       |

*(Note: These are baseline figures for the asynchronous orchestrator event loop without actual Docker-in-Docker instantiation).*

## Observations
- The event-driven architecture handles high concurrency well because operations are I/O bound and yielded back to the `asyncio` event loop.
- The `StateMachine` safely queues concurrent transitions without race conditions.
- No memory leaks were observed during the execution of 50 concurrent state machines.
