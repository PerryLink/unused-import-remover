from pathlib import Path

from unused_import_remover.analyzer import analyze_unused_imports
from unused_import_remover.models import UnusedImport
from unused_import_remover.rewriter import rewrite_source


def test_rewrite_removes_simple_import() -> None:
    source = "import os\nimport sys\nprint(os.name)\n"

    change = rewrite_source(
        Path("sample.py"),
        source,
        [
            UnusedImport(
                name="sys", lineno=2, col=0, message="'sys' imported but unused"
            )
        ],
    )

    assert change.changed is True
    assert change.new_content == "import os\nprint(os.name)\n"
    assert [item.text for item in change.removed_imports] == ["sys"]


def test_rewrite_removes_partial_from_import() -> None:
    source = "from pkg import a, b\nprint(a)\n"

    change = rewrite_source(
        Path("sample.py"),
        source,
        [UnusedImport(name="b", lineno=1, col=0, message="'b' imported but unused")],
    )

    assert change.changed is True
    assert change.new_content == "from pkg import a\nprint(a)\n"


def test_rewrite_handles_multiline_from_import() -> None:
    source = "from pkg import (\n    a,\n    b,\n    c,\n)\nprint(a)\nprint(c)\n"

    change = rewrite_source(
        Path("sample.py"),
        source,
        [UnusedImport(name="b", lineno=3, col=0, message="'b' imported but unused")],
    )

    assert change.changed is True
    assert (
        change.new_content
        == "from pkg import (\n    a,\n    c,\n)\nprint(a)\nprint(c)\n"
    )


def test_rewrite_skips_commented_partial_import() -> None:
    source = "from pkg import a, b  # keep layout\nprint(a)\n"

    change = rewrite_source(
        Path("sample.py"),
        source,
        [UnusedImport(name="b", lineno=1, col=0, message="'b' imported but unused")],
    )

    assert change.changed is False
    assert change.skipped_reason is not None


def test_rewrite_removes_unused_from_import_using_analyzer() -> None:
    source = "from pkg import a, b\nprint(a)\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is True
    assert change.new_content == "from pkg import a\nprint(a)\n"


def test_rewrite_removes_unused_aliased_import() -> None:
    source = "import os as operating_system\nprint('done')\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is True
    assert change.new_content == "print('done')\n"


def test_rewrite_skips_import_on_line_with_other_statement() -> None:
    source = "import os; import sys\nprint(os.name)\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is False
    assert change.skipped_reason is not None
    assert change.new_content == source


def test_rewrite_skips_one_line_suite_import() -> None:
    source = "def f(): import os\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is False
    assert change.skipped_reason is not None
    assert change.new_content == source


def test_rewrite_skips_fully_unused_commented_import() -> None:
    source = "import os  # keep layout\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is False
    assert change.skipped_reason is not None
    assert change.new_content == source


def test_rewrite_skips_when_removal_would_empty_block() -> None:
    source = "try:\n    import ujson\nexcept ImportError:\n    pass\n"
    unused = analyze_unused_imports(Path("sample.py"), source)

    change = rewrite_source(Path("sample.py"), source, unused)

    assert change.changed is False
    assert change.error is None
    assert change.skipped_reason is not None
    assert change.new_content == source
