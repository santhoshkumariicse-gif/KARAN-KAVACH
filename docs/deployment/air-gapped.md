# Air-Gapped Deployment Guide

KARAN-KAVACH is designed to operate seamlessly in highly restricted, no-internet Armed Forces environments. 

## Requirements for Air-Gapped Mode

When operating in `AIR_GAPPED` mode, the following must be pre-loaded on the host machine or local registry:
1. **Application Bundle**: The full `karan-kavach` source and compiled binaries.
2. **Local AI Models**: Offline, quantized LLMs (e.g. Llama 3 8B or Mixtral) served via a local inferencing engine (like Ollama or vLLM) exposed to `localhost`.
3. **Vulnerability Data**: Pre-downloaded, signed vulnerability databases (e.g. OSV offline bundles).
4. **Tool Binaries**: Semgrep, Trivy, and any other required scanners.
5. **Container Images**: The base images for the Sandbox execution environments must exist in the local Docker daemon.

## Security Constraints

In an Air-Gapped environment, KARAN-KAVACH enforces a strict **DENY OUTBOUND** network policy.
- The `RemoteProvider` for LLM generation is disabled at the policy level.
- The Orchestrator will refuse to transition to the `SCANNING` phase if it detects an external network dependency is required.

## Demo Simulation

To verify the system is capable of operating completely offline, you can run the built-in deterministic simulator:
```bash
python cli/main.py demo
```
This will execute the entire defensive loop (Discovery -> Patching -> Proof) entirely within local memory, mocking the expensive external dependencies.
