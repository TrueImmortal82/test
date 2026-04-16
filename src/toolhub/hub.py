from typing import Optional, Dict, Any
from .file_tools import read_file, read_file_chunk
from .search_tools import search_text, search_symbol
from .patch_tools import apply_patch, apply_patch_file
from .command_tools import run_command, CommandError
from .git_tools import git_diff, git_status


class ToolHub:
    """Unified interface for all agent tools."""
    
    def __init__(self, workspace: str = "."):
        self.workspace = workspace
    
    def read_file(self, path: str, limit: Optional[int] = None, offset: int = 0) -> str:
        return read_file(path, limit, offset)
    
    def read_file_chunk(self, path: str, start: int, end: int) -> str:
        return read_file_chunk(path, start, end)
    
    def search_text(
        self,
        pattern: str,
        path: str = ".",
        include: Optional[str] = None,
        context: int = 2
    ) -> str:
        return search_text(pattern, path, include, context)
    
    def search_symbol(
        self,
        symbol: str,
        path: str = ".",
        include: Optional[str] = None
    ) -> str:
        return search_symbol(symbol, path, include)
    
    def apply_patch(self, patch: str, path: Optional[str] = None) -> str:
        return apply_patch(patch, path or self.workspace)
    
    def apply_patch_file(self, patch_file: str, path: Optional[str] = None) -> str:
        return apply_patch_file(patch_file, path or self.workspace)
    
    def run_command(
        self,
        command: str,
        cwd: Optional[str] = None,
        env: Optional[Dict[str, str]] = None,
        timeout: int = 30,
        sandbox: bool = True
    ) -> str:
        return run_command(command, cwd, env, timeout, sandbox)
    
    def git_diff(
        self,
        path: Optional[str] = None,
        staged: bool = False,
        file: Optional[str] = None
    ) -> str:
        return git_diff(path or self.workspace, staged, file)
    
    def git_status(self, path: Optional[str] = None, short: bool = False) -> str:
        return git_status(path or self.workspace, short)