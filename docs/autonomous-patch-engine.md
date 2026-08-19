# Autonomous Patch Engine

The KARAN-KAVACH Patch Engine (Phase 6) translates confirmed vulnerability findings into candidate code patches safely and deterministically.

## Architecture

1. **Patch Context Builder**: Extends the core reasoning context, extracting only the relevant files required for fixing the bug without leaking unrelated secrets to the LLM.
2. **Patch Provider**: Accepts a `PatchRequest` and yields a structured `PatchProposal`. The AI specifies file paths, operations, and the explicit diff contents.
3. **Patch Validator**: Acts as a strict firewall for the LLM's output.
   - **Path Traversal Check**: Rejects any patches attempting to use `../` or absolute paths.
   - **Test Tampering Check**: Rejects attempts to blindly delete or neuter security tests in order to achieve a passing build.
   - **Binary Lock Check**: Rejects attempts to patch compiled DLLs or executables.
4. **Git Isolation**: The engine utilizes `git worktree add` to create a lightweight, completely isolated workspace for each patch.
5. **Project Profiles**: The isolated worktree is built and tested using safe, hard-coded command profiles (e.g. `pytest`, `npm test`). The LLM is never permitted to supply bash commands to execute the build.

## Security Controls

The primary defense mechanism is **Air-gapped Patching**. 

The LLM cannot patch the original system. It proposes a textual diff, the validator audits the diff, and the `GitWorktreeManager` applies the diff to a temporary ephemeral folder.

If the build or tests fail in this isolated workspace, the worktree is destroyed, and the original target remains fully untouched.
