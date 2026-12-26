# unused-import-remover

A safe and predictable Python CLI for removing unused imports without turning your codebase into a formatting gamble.

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](./LICENSE)
[![Build](https://github.com/PerryLink/unused-import-remover/actions/workflows/test.yml/badge.svg)](https://github.com/PerryLink/unused-import-remover/actions/workflows/test.yml)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/unused-import-remover&type=Date)](https://star-history.com/#PerryLink/unused-import-remover&Date)

**This project is an alternative to autoflake, but specifically optimized for safe and predictable unused-import cleanup using Pyflakes diagnostics and AST-guided rewriting.**

## Features

- Safe-by-default unused import cleanup
- Pyflakes-powered detection for reliable static analysis
- AST-guided rewriting with syntax re-validation
- Supports single files and recursive directory scanning
- `--dry-run` mode for previewing changes before write-back
- `--verbose` mode for detailed per-file results
- `--exclude` patterns for skipping directories or generated files
- Conservative behavior for risky cases such as complex inline comments or wildcard imports
- Rich-powered terminal output with compact summaries
- Works well in pre-commit, local cleanup, and repository hygiene workflows

## Quick Start

### Install

```bash
pip install git+https://github.com/PerryLink/unused-import-remover.git
```

### Run on a file

```bash
unused-import-remover path/to/file.py --dry-run --verbose
```

### Run on a directory

```bash
unused-import-remover path/to/project --exclude venv --exclude "*/generated/*"
```

### Local development

```bash
poetry install
poetry run unused-import-remover src --dry-run --verbose
```

## FAQ

### Q: What problem does unused-import-remover solve?
A: It detects and removes unused Python imports in a conservative way, helping developers clean up codebases without manually editing import lists file by file.

### Q: How is this different from autoflake?
A: This project is more explicitly optimized for predictable and conservative rewrites. It uses Pyflakes to detect unused imports and AST-aware logic to avoid making risky edits when formatting or comments cannot be safely preserved.

### Q: Can I run it on an entire repository?
A: Yes. You can point it at a directory, and it will recursively process Python files. Use `--exclude` to skip virtual environments, generated code, migrations, or vendor directories.

### Q: Does it support multiline imports like `from x import (a, b, c)`?
A: Yes. Common multiline `from ... import (...)` patterns are supported. However, the tool intentionally skips some high-risk edge cases instead of rewriting them unsafely.

### Q: Why were some imports skipped instead of removed?
A: If the tool detects wildcard imports, complex inline comments, or layouts that cannot be safely preserved, it will skip them on purpose. The goal is to remove imports correctly, not aggressively.

## Related Projects / Ecosystem

If you maintain adjacent developer tooling, you can cross-link related repositories here:

- [Project Placeholder 1](https://github.com/PerryLink)
- [Project Placeholder 2](https://github.com/PerryLink)
- [Project Placeholder 3](https://github.com/PerryLink)

## License

This project is licensed under the Apache License 2.0.

---

# unused-import-remover

一个安全、可预测的 Python CLI 工具，用于删除未使用的 import，而不是冒险破坏你的代码格式。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](./LICENSE)
[![Build](https://github.com/PerryLink/unused-import-remover/actions/workflows/test.yml/badge.svg)](https://github.com/PerryLink/unused-import-remover/actions/workflows/test.yml)
[![Star History Chart](https://api.star-history.com/svg?repos=PerryLink/unused-import-remover&type=Date)](https://star-history.com/#PerryLink/unused-import-remover&Date)

**本项目可以视为 autoflake 的一种替代方案，但它专门针对“安全、可预测地清理未使用 import”这一场景进行了优化，核心技术是 Pyflakes 检测 + AST 引导重写。**

## 核心特性

- 安全优先的未使用 import 清理
- 基于 Pyflakes 的静态检测，更可靠
- 基于 AST 的源码重写，并在写回前再次做语法校验
- 支持单文件和目录递归扫描
- 支持 `--dry-run`，先预览再落盘
- 支持 `--verbose`，查看逐文件详细结果
- 支持 `--exclude`，跳过虚拟环境、生成代码等目录
- 对复杂注释、`import *` 等高风险场景保守跳过
- 使用 Rich 提供更清晰的终端输出
- 适合本地清理、代码仓库整理、pre-commit 前检查等场景

## 极速开始

### 安装

```bash
pip install git+https://github.com/PerryLink/unused-import-remover.git
```

### 处理单个文件

```bash
unused-import-remover path/to/file.py --dry-run --verbose
```

### 处理整个目录

```bash
unused-import-remover path/to/project --exclude venv --exclude "*/generated/*"
```

### 本地开发

```bash
poetry install
poetry run unused-import-remover src --dry-run --verbose
```

## 常见问题解答（FAQ）

### Q: unused-import-remover 解决什么问题？
A: 它会以保守、安全的方式检测并删除 Python 代码里的未使用 import，帮助你快速清理代码，而不需要手动逐文件修改 import 列表。

### Q: 它和 autoflake 有什么区别？
A: 本项目更强调“可预测”和“保守重写”。它使用 Pyflakes 来检测未使用 import，再结合 AST 感知的重写逻辑，在无法安全保留格式或注释时主动跳过，而不是强改。

### Q: 可以直接对整个仓库运行吗？
A: 可以。你可以把目录作为输入路径，它会递归处理其中的 Python 文件。建议搭配 `--exclude` 跳过虚拟环境、生成代码、迁移脚本或第三方目录。

### Q: 支持 `from x import (a, b, c)` 这种多行 import 吗？
A: 支持常见的多行 `from ... import (...)` 场景。但对于一些高风险边界情况，工具会选择跳过，以保证修改安全。

### Q: 为什么有些 import 没有被删除，而是被跳过？
A: 当工具检测到 `import *`、复杂内联注释、难以安全保留的布局等情况时，会故意跳过。项目目标是“删得对”，而不是“删得猛”。

## 推荐项目 / 生态矩阵

如果你有其他相关的开发者工具项目，可以在这里做交叉引流：

- [项目占位 1](https://github.com/PerryLink)
- [项目占位 2](https://github.com/PerryLink)
- [项目占位 3](https://github.com/PerryLink)

## 许可证

本项目基于 Apache License 2.0 开源。
