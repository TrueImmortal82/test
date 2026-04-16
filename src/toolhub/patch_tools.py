import subprocess
from pathlib import Path
from typing import Optional


def apply_patch(patch: str, path: str = ".") -> str:
    """Apply a unified diff patch to files.
    
    Args:
        patch: Unified diff patch content
        path: Working directory for the patch
    
    Returns:
        Output from patch command
    """
    result = subprocess.run(
        ["patch", "-p1"],
        input=patch,
        capture_output=True,
        text=True,
        cwd=path
    )
    output = result.stdout + result.stderr
    if result.returncode != 0:
        raise RuntimeError(f"Patch failed: {output}")
    return output


def apply_patch_file(patch_file: str, path: str = ".") -> str:
    """Apply a patch from a file.
    
    Args:
        patch_file: Path to patch file
        path: Working directory for the patch
    
    Returns:
        Output from patch command
    """
    p = Path(patch_file)
    if not p.exists():
        raise FileNotFoundError(f"Patch file not found: {patch_file}")
    
    patch_content = p.read_text()
    return apply_patch(patch_content, path)