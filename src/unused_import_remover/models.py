from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass(frozen=True)
class UnusedImport:
    name: str
    lineno: int
    col: int
    message: str


@dataclass(frozen=True)
class Removal:
    lineno: int
    end_lineno: int
    text: str


@dataclass
class FileChange:
    path: Path
    changed: bool
    original_content: str
    new_content: str
    removed_imports: List[Removal] = field(default_factory=list)
    skipped_reason: Optional[str] = None
    error: Optional[str] = None


@dataclass
class Summary:
    files_scanned: int = 0
    files_changed: int = 0
    files_skipped: int = 0
    files_failed: int = 0
    imports_removed: int = 0
