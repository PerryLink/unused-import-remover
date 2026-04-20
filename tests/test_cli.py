from pathlib import Path

from click.testing import CliRunner

from unused_import_remover.cli import main


def test_cli_dry_run_reports_change(tmp_path: Path) -> None:
    target = tmp_path / "sample.py"
    target.write_text("import os\nimport sys\nprint(os.name)\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(main, [str(target), "--dry-run", "--verbose"])

    assert result.exit_code == 0
    assert "File results" in result.output
    assert "WOULD UPDATE" in result.output
    assert "Imports removed" in result.output
    assert "sys (lines 2-2)" in result.output
    assert (
        target.read_text(encoding="utf-8") == "import os\nimport sys\nprint(os.name)\n"
    )


def test_cli_updates_file(tmp_path: Path) -> None:
    target = tmp_path / "sample.py"
    target.write_text("import os\nimport sys\nprint(os.name)\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(main, [str(target)])

    assert result.exit_code == 0
    assert "Results" in result.output
    assert "UPDATED" in result.output
    assert "Mode" in result.output
    assert "apply" in result.output
    assert target.read_text(encoding="utf-8") == "import os\nprint(os.name)\n"


def test_cli_non_verbose_hides_unchanged_files(tmp_path: Path) -> None:
    changed = tmp_path / "changed.py"
    changed.write_text("import os\nimport sys\nprint(os.name)\n", encoding="utf-8")
    unchanged = tmp_path / "unchanged.py"
    unchanged.write_text("import os\nprint(os.name)\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(main, [str(tmp_path), "--dry-run"])

    assert result.exit_code == 0
    assert "Results" in result.output
    assert "changed.py" in result.output
    assert "unchanged.py" not in result.output
    assert "WOULD UPDATE" in result.output
