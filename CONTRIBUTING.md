# Contributing to unused-import-remover

Thank you for your interest in contributing to `unused-import-remover`.

This project is open to community contributions, but it is currently maintained primarily by an individual maintainer. That means reviews may take some time, and changes are evaluated carefully to keep the tool safe, predictable, and easy to maintain.

## Project Maintenance Status

- Current status: actively maintained by a solo maintainer
- Community issues and pull requests are welcome
- Feature scope is intentionally conservative
- Safety and correctness are prioritized over aggressive automation

## How to Report a Bug

Please open a GitHub Issue and include the following:

### Issue Template Requirements

- Python version
- Operating system
- Exact command you ran
- Expected behavior
- Actual behavior
- Minimal reproducible example
- Sample input file if relevant
- Output, error message, or traceback if available

A good bug report helps reproduce the problem quickly and increases the chance of a fast fix.

## Suggesting Features

Feature requests are welcome, but please keep in mind that this project is designed around a conservative philosophy:

- safe rewrites first
- minimal and predictable behavior
- no unnecessary complexity

When proposing a feature, explain:

- the real user problem
- why the current workflow is insufficient
- what edge cases should be considered

## Local Development Setup

### 1. Clone the repository

```bash
git clone https://github.com/PerryLink/unused-import-remover.git
cd unused-import-remover
```

### 2. Install dependencies

```bash
poetry install
```

### 3. Run the CLI locally

```bash
poetry run python -m unused_import_remover --help
poetry run unused-import-remover --help
```

### 4. Run tests and checks

```bash
poetry run pytest
poetry run black --check .
poetry run mypy src
```

## Code Style

Please follow these standards before opening a Pull Request:

- Follow PEP 8
- Keep the implementation simple and focused
- Prefer safe behavior over aggressive rewriting
- Add or update tests for any behavior change
- Make sure all tests pass locally

## Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make focused changes
4. Add or update tests
5. Run formatting, tests, and type checks locally
6. Open a Pull Request with a clear description

### PR Checklist

- [ ] The change solves one clear problem
- [ ] Code follows PEP 8
- [ ] Tests were added or updated if needed
- [ ] `pytest` passes
- [ ] `black --check .` passes
- [ ] `mypy src` passes
- [ ] The PR description explains why the change is needed

## What Kind of Contributions Are Most Helpful?

The most valuable contributions right now are:

- bug fixes
- edge-case handling improvements
- CLI usability improvements
- better test coverage
- documentation improvements
- safer rewrite behavior for real-world Python code

## Communication

Please be respectful and concise in issues and pull requests. Clear examples and reproducible cases are always appreciated.

## License

By contributing to this project, you agree that your contributions will be licensed under the Apache License 2.0.

## Call to Action

If you find this project helpful, please give it a ⭐️ Star!
