import subprocess
from pathlib import Path
from typing import Optional


def git_diff(
    path: Optional[str] = None,
    staged: bool = False,
    file: Optional[str] = None
) -> str:
    """Get git diff output.
    
    Args:
        path: Path to repo or file
        staged: Show staged changes only
        file: Specific file to diff
    
    Returns:
        Git diff output
    """
    cmd = ["git", "diff"]
    if staged:
        cmd.append("--staged")
    if file:
        cmd.extend(["--", file])
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=path
    )
    return result.stdout if result.stdout else ""


def git_status(path: Optional[str] = None, short: bool = False) -> str:
    """Get git status output.
    
    Args:
        path: Path to repo
        short: Use short format
    
    Returns:
        Git status output
    """
    cmd = ["git", "status"]
    if short:
        cmd.append("--short")
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        cwd=path
    )
    return result.stdout