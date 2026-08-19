from typing import Any

class ProjectProfile:
    """Defines safe, predefined commands for build and test validations."""

    def __init__(self, syntax_cmd: list[str], test_cmd: list[str]):
        self.syntax_cmd = syntax_cmd
        self.test_cmd = test_cmd

    def get_syntax_command(self) -> list[str]:
        return self.syntax_cmd
        
    def get_test_command(self) -> list[str]:
        return self.test_cmd


# Pre-defined profiles mapping
PROFILES = {
    "python": ProjectProfile(
        syntax_cmd=["python", "-m", "py_compile"],
        test_cmd=["pytest"]
    ),
    "node": ProjectProfile(
        syntax_cmd=["node", "--check"],
        test_cmd=["npm", "test"]
    ),
    "go": ProjectProfile(
        syntax_cmd=["go", "build"],
        test_cmd=["go", "test", "./..."]
    )
}

def get_profile_for_repository(workspace_path: str) -> ProjectProfile:
    """Determine the project profile based on workspace indicators. Defaults to python for Kavach."""
    return PROFILES["python"]
