from pathlib import Path

from unused_import_remover.files import (
    discover_python_files,
    read_source_file,
    should_exclude,
    write_source_file,
)


def test_discover_python_files_respects_exclude(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("print('ok')\n", encoding="utf-8")
    excluded_dir = tmp_path / "venv"
    excluded_dir.mkdir()
    (excluded_dir / "skip.py").write_text("print('skip')\n", encoding="utf-8")

    files = discover_python_files(tmp_path, ["venv", "*/venv/*"])

    assert files == [tmp_path / "keep.py"]


def test_read_and_write_source_file_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "sample.py"
    path.write_text("import os\n", encoding="utf-8")

    source_file = read_source_file(path)
    write_source_file(path, "print('done')\n", source_file.encoding)

    assert path.read_text(encoding="utf-8") == "print('done')\n"
