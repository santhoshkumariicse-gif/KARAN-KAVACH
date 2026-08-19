import asyncio
import time
import structlog

from core.remediation.project_profiles import get_profile_for_repository
from core.regression.models import RegressionResult, ReplayResult, ReplayStatus
from core.regression.replay import AttackReplayer
from core.validation.models import ValidationRequest

logger = structlog.get_logger(__name__)


class RegressionEngine:
    """Runs build, tests, and attack replays inside the isolated patched worktree."""

    def __init__(self, replayer: AttackReplayer):
        self.replayer = replayer

    async def _run_command(self, cmd: list[str], cwd: str) -> tuple[int, str]:
        """Safely execute a predefined project profile command."""
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                cwd=cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return process.returncode, stdout.decode() + "\n" + stderr.decode()
        except Exception as e:
            return -1, str(e)

    async def run_regression(self, patch_id: str, worktree_path: str, original_validation_request: ValidationRequest | None) -> RegressionResult:
        """
        Executes the full regression suite on a patched worktree.
        1. Syntax/Build check
        2. Unit tests
        3. Attack Replay
        """
        logger.info("REGRESSION_STARTED", patch_id=patch_id, worktree=worktree_path)
        start_time = time.perf_counter()
        
        profile = get_profile_for_repository(worktree_path)
        
        tests_run = 0
        tests_passed = 0
        tests_failed = 0
        
        # 1. Syntax / Build
        syntax_cmd = profile.get_syntax_command()
        code, output = await self._run_command(syntax_cmd, worktree_path)
        tests_run += 1
        if code == 0:
            tests_passed += 1
        else:
            tests_failed += 1
            logger.error("Build/Syntax check failed", patch_id=patch_id, output=output)
            
        # 2. Functional Tests
        if tests_failed == 0:
            test_cmd = profile.get_test_command()
            code, output = await self._run_command(test_cmd, worktree_path)
            tests_run += 1
            if code == 0:
                tests_passed += 1
            else:
                tests_failed += 1
                logger.error("Functional tests failed", patch_id=patch_id, output=output)
                
        # 3. Attack Replay
        replay_result = None
        if tests_failed == 0 and original_validation_request:
            replay_result = await self.replayer.replay(original_validation_request)
            tests_run += 1
            if replay_result.status == ReplayStatus.BLOCKED:
                tests_passed += 1
            else:
                tests_failed += 1
                
        logger.info("REGRESSION_COMPLETED", patch_id=patch_id, passed=tests_passed, failed=tests_failed)
        
        return RegressionResult(
            patch_id=patch_id,
            tests_run=tests_run,
            tests_passed=tests_passed,
            tests_failed=tests_failed,
            duration_seconds=time.perf_counter() - start_time,
            replay_result=replay_result
        )
