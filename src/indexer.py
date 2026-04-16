from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import subprocess


@dataclass
class SearchResult:
    file_path: str
    line_number: int
    line_content: str
    symbol_type: Optional[str] = None
    symbol_name: Optional[str] = None


class ProjectIndexer:
    def __init__(self, root_path: Path):
        self.root_path = root_path

    def index_text(self, pattern: str, file_pattern: str = "*.py") -> list[SearchResult]:
        results = []
        try:
            cmd = [
                "rg",
                "-n",
                "--type", "py",
                pattern,
                str(self.root_path),
            ]
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self.root_path,
            )
            if proc.returncode == 0:
                for line in proc.stdout.strip().split("\n"):
                    if not line:
                        continue
                    parts = line.split(":", 2)
                    if len(parts) >= 3:
                        results.append(SearchResult(
                            file_path=parts[0],
                            line_number=int(parts[1]),
                            line_content=parts[2],
                        ))
        except Exception:
            pass
        return results

    def index_symbols(self) -> list[SearchResult]:
        results = []
        patterns = {
            "def ": "function",
            "class ": "class",
            "async def ": "function",
        }
        for pattern, sym_type in patterns.items():
            results.extend(self._search_symbol(pattern, sym_type))
        return sorted(results, key=lambda r: (r.file_path, r.line_number))

    def _search_symbol(self, pattern: str, symbol_type: str) -> list[SearchResult]:
        results = []
        try:
            cmd = ["rg", "-n", "--type", "py", pattern, str(self.root_path)]
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=self.root_path,
            )
            if proc.returncode == 0:
                for line in proc.stdout.strip().split("\n"):
                    if not line:
                        continue
                    parts = line.split(":", 2)
                    if len(parts) >= 3:
                        line_content = parts[2]
                        name = self._extract_symbol_name(line_content, pattern)
                        results.append(SearchResult(
                            file_path=parts[0],
                            line_number=int(parts[1]),
                            line_content=line_content,
                            symbol_type=symbol_type,
                            symbol_name=name,
                        ))
        except Exception:
            pass
        return results

    def _extract_symbol_name(self, line: str, prefix: str) -> Optional[str]:
        stripped = line.strip()
        if stripped.startswith(prefix):
            name = stripped[len(prefix):].strip()
            if "(" in name:
                name = name[:name.index("(")]
            return name
        return None

    def search_by_name(self, name: str) -> list[SearchResult]:
        pattern = f"\\b{name}\\b"
        results = self.index_text(pattern)
        for r in results:
            r.symbol_name = name
        return results

    def search_by_text(self, text: str) -> list[SearchResult]:
        return self.index_text(text)