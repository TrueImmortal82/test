from pathlib import Path
from typing import Optional


def read_file(path: str, limit: Optional[int] = None, offset: int = 0) -> str:
    """Read entire file contents.
    
    Args:
        path: Absolute path to file
        limit: Maximum lines to read
        offset: Line number to start from (0-indexed)
    
    Returns:
        File contents as string
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not p.is_file():
        raise ValueError(f"Not a file: {path}")
    
    lines = p.read_text().splitlines()
    if offset > 0:
        lines = lines[offset:]
    if limit is not None:
        lines = lines[:limit]
    
    return "\n".join(lines)


def read_file_chunk(path: str, start: int, end: int) -> str:
    """Read a specific chunk of a file by line numbers.
    
    Args:
        path: Absolute path to file
        start: Start line (0-indexed, inclusive)
        end: End line (exclusive)
    
    Returns:
        File contents as string
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not p.is_file():
        raise ValueError(f"Not a file: {path}")
    
    lines = p.read_text().splitlines()
    return "\n".join(lines[start:end])