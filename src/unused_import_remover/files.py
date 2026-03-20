from __future__ import annotations

import tokenize
from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path
from typing import List, Sequence


COMMON_ENCODINGS = ("utf-8", "utf-8-sig", "gbk", "latin-1")


@dataclass(frozen=True)
class SourceFile:
    path: Path
    content: str
    encoding: str


def should_exclude(path: Path, root: Path, patterns: Sequence[str]) -> bool:
    if not patterns:
        return False

    relative = path.relative_to(root).as_posix() if path != root else path.name
    candidates = {relative, path.name}
    if path.is_dir():
        candidates.add(f"{relative}/")

    for pattern in patterns:
        normalized = pattern.replace("\\", "/")
        if any(fnmatch(candidate, normalized) for candidate in candidates):
            return True
        if path.is_dir() and any(part == normalized.rstrip("/") for part in path.parts):
            return True
    return False


def discover_python_files(target: Path, exclude_patterns: Sequence[str]) -> List[Path]:
    target = target.resolve()
    if not target.exists():
        raise FileNotFoundError(f"Path does not exist: {target}")

    if target.is_file():
        if target.suffix != ".py":
            return []
        root = target.parent
        return [] if should_exclude(target, root, exclude_patterns) else [target]

    root = target
    files: List[Path] = []
    for path in sorted(target.rglob("*.py")):
        if any(
            should_exclude(parent, root, exclude_patterns)
            for parent in path.parents
            if parent == root or root in parent.parents
        ):
            continue
        if should_exclude(path, root, exclude_patterns):
            continue
        files.append(path)
    return files


def read_source_file(path: Path) -> SourceFile:
    try:
        with tokenize.open(path) as handle:
            return SourceFile(
                path=path, content=handle.read(), encoding=handle.encoding
            )
    except (SyntaxError, UnicodeDecodeError, LookupError):
        raw = path.read_bytes()
        for encoding in COMMON_ENCODINGS:
            try:
                return SourceFile(
                    path=path, content=raw.decode(encoding), encoding=encoding
                )
            except UnicodeDecodeError:
                continue
        raise UnicodeDecodeError("unknown", b"", 0, 1, f"Unable to decode {path}")


def write_source_file(path: Path, content: str, encoding: str) -> None:
    with path.open("w", encoding=encoding, newline="") as handle:
        handle.write(content)
