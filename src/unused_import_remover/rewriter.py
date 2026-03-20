from __future__ import annotations

import ast
from pathlib import Path
from typing import List, Sequence, Set, Tuple, Union

from unused_import_remover.models import FileChange, Removal, UnusedImport

ImportNode = Union[ast.Import, ast.ImportFrom]


class UnsafeRewriteError(Exception):
    pass


def rewrite_source(
    path: Path, source: str, unused_imports: Sequence[UnusedImport]
) -> FileChange:
    if not unused_imports:
        return FileChange(
            path=path, changed=False, original_content=source, new_content=source
        )

    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return FileChange(
            path=path,
            changed=False,
            original_content=source,
            new_content=source,
            error=f"Syntax error: {exc.msg}",
        )

    try:
        replacements, removals = _build_replacements(source, tree, unused_imports)
        if not replacements:
            return FileChange(
                path=path,
                changed=False,
                original_content=source,
                new_content=source,
                skipped_reason="No safely rewritable unused imports found.",
            )
        new_content = _apply_replacements(source, replacements)
        ast.parse(new_content, filename=str(path))
    except UnsafeRewriteError as exc:
        return FileChange(
            path=path,
            changed=False,
            original_content=source,
            new_content=source,
            skipped_reason=str(exc),
        )
    except SyntaxError as exc:
        return FileChange(
            path=path,
            changed=False,
            original_content=source,
            new_content=source,
            skipped_reason=f"Rewrite would produce invalid syntax: {exc.msg}",
        )

    return FileChange(
        path=path,
        changed=new_content != source,
        original_content=source,
        new_content=new_content,
        removed_imports=removals,
    )


def _build_replacements(
    source: str, tree: ast.AST, unused_imports: Sequence[UnusedImport]
) -> Tuple[List[Tuple[int, int, str]], List[Removal]]:
    lines = source.splitlines(keepends=True)
    unused_names: Set[str] = {item.name for item in unused_imports}
    replacements: List[Tuple[int, int, str]] = []
    removals: List[Removal] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue

        if isinstance(node, ast.ImportFrom) and any(
            alias.name == "*" for alias in node.names
        ):
            continue

        alias_pairs = [(_bound_name(alias, node), alias) for alias in node.names]
        matched_aliases = [
            alias for bound_name, alias in alias_pairs if bound_name in unused_names
        ]
        if not matched_aliases:
            continue

        if not _is_safely_rewritable(source, node):
            raise UnsafeRewriteError(
                f"Skipped {path_label(node)} because it contains formatting or comments that cannot be safely preserved."
            )

        kept_aliases = [
            alias for bound_name, alias in alias_pairs if bound_name not in unused_names
        ]
        start = node.lineno
        end = node.end_lineno or node.lineno
        original_text = "".join(lines[start - 1 : end])

        if not kept_aliases:
            replacement = ""
        else:
            replacement = _render_import(node, kept_aliases)
            if original_text.endswith("\r\n"):
                replacement = replacement + "\r\n"
            elif original_text.endswith("\n"):
                replacement = replacement + "\n"

        replacements.append((start, end, replacement))

        for alias in matched_aliases:
            removals.append(
                Removal(
                    lineno=start,
                    end_lineno=end,
                    text=_alias_to_text(alias),
                )
            )

    replacements.sort(key=lambda item: item[0], reverse=True)
    removals.sort(key=lambda item: (item.lineno, item.end_lineno, item.text))
    return replacements, removals


def _apply_replacements(
    source: str, replacements: Sequence[Tuple[int, int, str]]
) -> str:
    lines = source.splitlines(keepends=True)
    for start, end, replacement in replacements:
        lines[start - 1 : end] = [replacement]
    return "".join(lines)


def _is_safely_rewritable(source: str, node: ImportNode) -> bool:
    lines = source.splitlines()
    line = lines[node.lineno - 1]
    segment = ast.get_source_segment(source, node)
    end_lineno = node.end_lineno or node.lineno
    if segment is None or node.end_col_offset is None or end_lineno > len(lines):
        return False
    if "#" in line or ";" in line or "#" in segment or ";" in segment:
        return False

    start_bytes = line.encode("utf-8")
    if start_bytes[: node.col_offset].decode("utf-8", "ignore").strip():
        return False

    end_bytes = lines[end_lineno - 1].encode("utf-8")
    if end_bytes[node.end_col_offset :].decode("utf-8", "ignore").strip():
        return False

    return True


def _render_import(node: ImportNode, aliases: Sequence[ast.alias]) -> str:
    indent = " " * getattr(node, "col_offset", 0)
    multiline = (node.end_lineno or node.lineno) > node.lineno

    if isinstance(node, ast.Import):
        return (
            indent + "import " + ", ".join(_alias_to_text(alias) for alias in aliases)
        )

    module = "." * node.level + (node.module or "")
    names = [_alias_to_text(alias) for alias in aliases]
    if multiline and len(names) > 1:
        inner = ",\n".join(f"{indent}    {name}" for name in names)
        return f"{indent}from {module} import (\n{inner},\n{indent})"
    return indent + f"from {module} import " + ", ".join(names)


def _alias_to_text(alias: ast.alias) -> str:
    if alias.asname:
        return f"{alias.name} as {alias.asname}"
    return alias.name


def _bound_name(alias: ast.alias, node: ImportNode) -> str:
    if alias.asname:
        return alias.asname
    if isinstance(node, ast.Import):
        return alias.name.split(".")[0]
    return alias.name


def path_label(node: ast.AST) -> str:
    return f"line {getattr(node, 'lineno', '?')}"
