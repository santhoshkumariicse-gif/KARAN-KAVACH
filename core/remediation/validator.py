import os
import structlog
from core.remediation.models import PatchProposal

logger = structlog.get_logger(__name__)


class PatchValidator:
    """Validates patch boundaries to prevent path traversal and arbitrary modifications."""

    def __init__(self, workspace_root: str):
        self.workspace_root = os.path.abspath(workspace_root)

    def is_path_safe(self, file_path: str) -> bool:
        """Ensure the path is within the authorized workspace and is not an absolute/system path."""
        if not file_path:
            return False
            
        # Prevent absolute paths
        if os.path.isabs(file_path):
            return False
            
        # Prevent path traversal
        if ".." in file_path or file_path.startswith("/"):
            return False
            
        # Ensure it resolves within the workspace
        resolved_path = os.path.abspath(os.path.join(self.workspace_root, file_path))
        return resolved_path.startswith(self.workspace_root)

    def is_file_test_file(self, file_path: str) -> bool:
        """Detect if the file is a test file."""
        lower_path = file_path.lower()
        return "test" in lower_path or "spec" in lower_path

    def validate_proposal(self, proposal: PatchProposal) -> tuple[bool, str | None]:
        """Validate the entire patch proposal for security constraints."""
        if not proposal.file_changes:
            return False, "Patch proposal contains no file changes."

        for change in proposal.file_changes:
            if not self.is_path_safe(change.file_path):
                return False, f"Unauthorized file modification attempt detected: {change.file_path}"
                
            # Test tampering detection
            # AI patches should generally target source code, not rewrite tests to make them pass.
            if self.is_file_test_file(change.file_path) and change.operation in ["MODIFY", "DELETE"]:
                # Require manual authorization for test modifications (for this phase, we reject automatically)
                return False, f"Test tampering detected. Modifying {change.file_path} is not permitted autonomously."

            # Binary modifications block (rough check based on extension)
            if change.file_path.endswith((".exe", ".dll", ".so", ".bin", ".pyc")):
                return False, f"Modifying binary or compiled files is not permitted: {change.file_path}"
                
        return True, None
