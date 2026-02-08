from __future__ import annotations

import ast
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from pyflakes.checker import Checker  # type: ignore[import-untyped]
from pyflakes.messages import UnusedImport as PyflakesUnusedImport  # type: ignore[import-untyped]

from unused_import_remover.models import UnusedImport


def _bound_name(alias: ast.alias, node: Union[ast.Import, ast.ImportFrom]) -> str:
    if alias.asname:
        return alias.asname
    if isinstance(node, ast.Import):
        return alias.name.split(".")[0]
    return alias.name


def _pyflakes_label(alias: ast.alias, node: Union[ast.Import, ast.ImportFrom]) -> str:
    label = alias.name
    if isinstance(node, ast.ImportFrom):
        prefix = "." * node.level
        if node.module:
            prefix += node.module + "."
        label = prefix + alias.name
    if alias.asname and alias.asname != label.split(".")[-1]:
        label += f" as {alias.asname}"
    return label


def _build_import_index(
    tree: ast.AST,
) -> Dict[Tuple[int, int], List[Tuple[str, str]]]:
    index: Dict[Tuple[int, int], List[Tuple[str, str]]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        for alias in node.names:
            key = (node.lineno, node.col_offset)
            index.setdefault(key, []).append(
                (_pyflakes_label(alias, node), _bound_name(alias, node))
            )
    return index


def _build_label_map(
    index: Dict[Tuple[int, int], List[Tuple[str, str]]],
) -> Dict[str, Optional[str]]:
    labels: Dict[str, Optional[str]] = {}
    for entries in index.values():
        for label, bound_name in entries:
            if label in labels and labels[label] != bound_name:
                labels[label] = None
            else:
                labels[label] = bound_name
    return labels


def analyze_unused_imports(path: Path, source: str) -> List[UnusedImport]:
    tree = ast.parse(source, filename=str(path))
    checker = Checker(tree, str(path))
    import_index = _build_import_index(tree)
    label_map = _build_label_map(import_index)
    unused: List[UnusedImport] = []

    for message in checker.messages:
        if not isinstance(message, PyflakesUnusedImport):
            continue
        name = str(message.message_args[0])
        bound_name = None
        for label, bound in import_index.get((message.lineno, message.col), []):
            if label == name:
                bound_name = bound
                break
        if bound_name is None:
            bound_name = label_map.get(name)
        if bound_name is not None:
            name = bound_name
        unused.append(
            UnusedImport(
                name=name,
                lineno=message.lineno,
                col=message.col,
                message=message.message % message.message_args,
            )
        )

    unused.sort(key=lambda item: (item.lineno, item.col, item.name))
    return unused
