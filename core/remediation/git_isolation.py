import os
import tempfile
import asyncio
import shutil
import structlog
from pathlib import Path

logger = structlog.get_logger(__name__)


class GitWorktreeManager:
    """Manages isolated git worktrees for applying and testing patches safely."""

    def __init__(self, base_repo_path: str):
        self.base_repo_path = os.path.abspath(base_repo_path)
        
    async def _run_git_cmd(self, *args, cwd: str) -> tuple[int, str, str]:
        cmd = ["git"] + list(args)
        process = await asyncio.create_subprocess_exec(
            *cmd,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        return process.returncode, stdout.decode().strip(), stderr.decode().strip()

    async def create_worktree(self, branch_name: str) -> str:
        """Create a new git worktree and return its absolute path."""
        # We will create worktrees in a temporary directory outside the main repo
        temp_dir = tempfile.mkdtemp(prefix="kavach_worktree_")
        
        logger.debug("Creating git worktree", branch=branch_name, path=temp_dir)
        
        # git worktree add -b <branch_name> <path>
        code, stdout, stderr = await self._run_git_cmd("worktree", "add", "-b", branch_name, temp_dir, cwd=self.base_repo_path)
        
        if code != 0:
            shutil.rmtree(temp_dir, ignore_errors=True)
            raise RuntimeError(f"Failed to create git worktree: {stderr}")
            
        return temp_dir

    async def apply_file_changes(self, worktree_path: str, file_path: str, new_content: str) -> None:
        """Apply a patch by writing the new content to the file within the worktree."""
        target_file = os.path.join(worktree_path, file_path)
        
        # Ensure the directory exists (in case the patch proposes a new file in a new dir)
        os.makedirs(os.path.dirname(target_file), exist_ok=True)
        
        with open(target_file, "w") as f:
            f.write(new_content)
            
    async def commit_changes(self, worktree_path: str, message: str) -> str:
        """Commit the changes in the worktree and return the commit hash."""
        await self._run_git_cmd("add", ".", cwd=worktree_path)
        code, _, stderr = await self._run_git_cmd("commit", "-m", message, cwd=worktree_path)
        if code != 0:
            raise RuntimeError(f"Failed to commit patch in worktree: {stderr}")
            
        # Get commit hash
        code, stdout, _ = await self._run_git_cmd("rev-parse", "HEAD", cwd=worktree_path)
        return stdout

    async def destroy_worktree(self, worktree_path: str) -> None:
        """Remove the worktree and clean up the temporary directory."""
        logger.debug("Destroying git worktree", path=worktree_path)
        
        # git worktree remove --force <path>
        await self._run_git_cmd("worktree", "remove", "--force", worktree_path, cwd=self.base_repo_path)
        
        # Double check directory is deleted
        if os.path.exists(worktree_path):
            shutil.rmtree(worktree_path, ignore_errors=True)
