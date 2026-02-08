from __future__ import annotations

from pathlib import Path
from typing import Sequence

import click
from rich.console import Console
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table

from unused_import_remover.analyzer import analyze_unused_imports
from unused_import_remover.files import (
    discover_python_files,
    read_source_file,
    write_source_file,
)
from unused_import_remover.models import FileChange, Summary
from unused_import_remover.rewriter import rewrite_source

console = Console()


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("target", type=click.Path(path_type=Path, exists=True))
@click.option("--dry-run", is_flag=True, help="Show changes without modifying files.")
@click.option("--verbose", is_flag=True, help="Show per-file details.")
@click.option(
    "--exclude",
    multiple=True,
    help="Glob pattern to exclude files or directories. Can be used multiple times.",
)
def main(target: Path, dry_run: bool, verbose: bool, exclude: Sequence[str]) -> None:
    """Detect and remove unused imports from a Python file or directory."""

    try:
        files = discover_python_files(target, exclude)
    except FileNotFoundError as exc:
        raise click.ClickException(str(exc)) from exc

    if not files:
        console.print("[yellow]No Python files found.[/yellow]")
        raise SystemExit(0)

    summary = Summary(files_scanned=len(files))
    changes = _process_files(files, dry_run=dry_run, verbose=verbose)

    for change in changes:
        if change.error:
            summary.files_failed += 1
        elif change.changed:
            summary.files_changed += 1
            summary.imports_removed += len(change.removed_imports)
        elif change.skipped_reason:
            summary.files_skipped += 1

    _print_summary(summary, dry_run)

    if summary.files_failed:
        raise SystemExit(1)
    raise SystemExit(0)


def _process_files(
    files: Sequence[Path], dry_run: bool, verbose: bool
) -> list[FileChange]:
    changes: list[FileChange] = []
    use_progress = len(files) > 1 and not verbose

    if use_progress:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            task_id = progress.add_task("Scanning files", total=len(files))
            for path in files:
                change = _process_single_file(path, dry_run=dry_run)
                changes.append(change)
                progress.advance(task_id)
    else:
        for path in files:
            changes.append(_process_single_file(path, dry_run=dry_run))

    if verbose:
        _print_file_results(changes, dry_run)
    else:
        _print_compact_results(changes, dry_run)

    return changes


def _process_single_file(path: Path, dry_run: bool) -> FileChange:
    try:
        source_file = read_source_file(path)
        unused_imports = analyze_unused_imports(path, source_file.content)
        change = rewrite_source(path, source_file.content, unused_imports)
        if change.changed and not dry_run:
            write_source_file(path, change.new_content, source_file.encoding)
        return change
    except SyntaxError as exc:
        return FileChange(
            path=path,
            changed=False,
            original_content="",
            new_content="",
            error=f"Syntax error: {exc.msg}",
        )
    except Exception as exc:
        return FileChange(
            path=path,
            changed=False,
            original_content="",
            new_content="",
            error=str(exc),
        )


def _print_file_results(changes: Sequence[FileChange], dry_run: bool) -> None:
    table = Table(title="File results")
    table.add_column("File")
    table.add_column("Status")
    table.add_column("Details")

    for change in changes:
        status, style, details = _describe_change(change, dry_run)
        table.add_row(
            _display_path(change.path), f"[{style}]{status}[/{style}]", details
        )

    console.print(table)


def _describe_change(change: FileChange, dry_run: bool) -> tuple[str, str, str]:
    if change.error:
        return "FAILED", "red", change.error

    if change.changed:
        status = "WOULD UPDATE" if dry_run else "UPDATED"
        details = ", ".join(
            f"{removal.text} (lines {removal.lineno}-{removal.end_lineno})"
            for removal in change.removed_imports
        )
        return status, "green", details

    if change.skipped_reason:
        return "SKIPPED", "yellow", change.skipped_reason

    return "UNCHANGED", "dim", "No unused imports found."


def _print_compact_results(changes: Sequence[FileChange], dry_run: bool) -> None:
    visible_changes = [
        change
        for change in changes
        if change.changed or change.skipped_reason or change.error
    ]
    if not visible_changes:
        return

    table = Table(title="Results")
    table.add_column("File")
    table.add_column("Status")
    table.add_column("Details")

    for change in visible_changes:
        status, style, details = _describe_change(change, dry_run)
        table.add_row(
            _display_path(change.path), f"[{style}]{status}[/{style}]", details
        )

    console.print(table)


def _display_path(path: Path) -> str:
    try:
        return path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return path.name


def _print_summary(summary: Summary, dry_run: bool) -> None:
    title = "Dry run summary" if dry_run else "Summary"
    table = Table(title=title)
    table.add_column("Metric")
    table.add_column("Value", justify="right")
    table.add_row("Mode", "dry-run" if dry_run else "apply")
    table.add_row("Files scanned", str(summary.files_scanned))
    table.add_row("Files changed", str(summary.files_changed))
    table.add_row("Files skipped", str(summary.files_skipped))
    table.add_row("Files failed", str(summary.files_failed))
    table.add_row("Imports removed", str(summary.imports_removed))
    console.print(table)
