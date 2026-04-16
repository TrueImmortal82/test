import subprocess
from pathlib import Path
from typing import Optional


def search_text(
    pattern: str,
    path: str = ".",
    include: Optional[str] = None,
    context: int = 2
) -> str:
    """Search text content in files using grep.
    
    Args:
        pattern: Regex pattern to search for
        path: Directory or file path to search in
        include: File pattern to include (e.g., "*.py")
        context: Number of lines of context around matches
    
    Returns:
        Grep-style output with matches
    """
    cmd = ["grep", "-n", "-H"]
    if context > 0:
        cmd.extend(["-C", str(context)])
    if include:
        cmd.extend(["--include", include])
    cmd.extend([pattern, path])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout if result.stdout else result.stderr


def search_symbol(
    symbol: str,
    path: str = ".",
    include: Optional[str] = None
) -> str:
    """Search for symbol definitions (functions, classes) in code files.
    
    Args:
        symbol: Symbol name to search for
        path: Directory or file path to search in
        include: File pattern to include
    
    Returns:
        Search results with definitions
    """
    cmd = ["grep", "-n", "-H", "--include", "*.py"]
    if include:
        cmd[4] = include
    cmd.extend([f"def {symbol}|class {symbol}", path])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout if result.stdout else result.stderr