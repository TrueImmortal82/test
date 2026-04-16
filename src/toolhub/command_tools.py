import subprocess
import os
from pathlib import Path
from typing import Optional, Dict, List


ALLOWED_COMMANDS = {
    "ls", "cat", "head", "tail", "grep", "find", "wc", "sort", "uniq",
    "git", "python", "pip", "pytest", "ruff", "uv",
    "mkdir", "touch", "rm", "cp", "mv", "chmod", "pwd", "cd", "echo",
}


class CommandError(Exception):
    """Raised when command execution fails."""
    pass


def run_command(
    command: str,
    cwd: Optional[str] = None,
    env: Optional[Dict[str, str]] = None,
    timeout: int = 30,
    sandbox: bool = True
) -> str:
    """Run a shell command in a sandboxed environment.
    
    Args:
        command: Command to run
        cwd: Working directory
        env: Environment variables
        timeout: Timeout in seconds
        sandbox: Whether to use sandbox restrictions
    
    Returns:
        Command output
    
    Raises:
        CommandError: If command is not allowed or execution fails
    """
    cmd_parts = command.strip().split()
    if not cmd_parts:
        raise CommandError("Empty command")
    
    base_cmd = cmd_parts[0].split("/")[-1]
    
    if sandbox:
        if base_cmd not in ALLOWED_COMMANDS:
            raise CommandError(f"Command not allowed in sandbox: {base_cmd}")
    
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=merged_env,
        timeout=timeout
    )
    
    if result.returncode != 0:
        raise CommandError(f"Command failed: {result.stderr}")
    
    return result.stdout