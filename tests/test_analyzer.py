from pathlib import Path

from unused_import_remover.analyzer import analyze_unused_imports


def test_analyze_unused_imports_returns_unused_names() -> None:
    source = "import os\nimport sys\nprint(os.name)\n"

    unused = analyze_unused_imports(Path("sample.py"), source)

    assert [item.name for item in unused] == ["sys"]
    assert unused[0].lineno == 2


def test_analyze_unused_imports_returns_bound_name_for_from_import() -> None:
    source = "from pkg import a, b\nprint(a)\n"

    unused = analyze_unused_imports(Path("sample.py"), source)

    assert [item.name for item in unused] == ["b"]


def test_analyze_unused_imports_handles_aliases_and_dotted_imports() -> None:
    source = (
        "import os as operating_system\n"
        "import json.decoder as decoder\n"
        "from pkg import value as renamed\n"
    )

    unused = analyze_unused_imports(Path("sample.py"), source)

    assert [item.name for item in unused] == [
        "operating_system",
        "decoder",
        "renamed",
    ]


def test_analyze_unused_imports_uses_message_location_to_resolve_label() -> None:
    source = "import a.b\nfrom a import b\nprint(b)\n"

    unused = analyze_unused_imports(Path("sample.py"), source)

    assert [item.name for item in unused] == ["a"]
