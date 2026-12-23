# Ambit

A value-blind environment variable auditor for the terminal.

## Overview

Ambit scans source code and configuration files, compares what the code uses against what the project declares, and reports missing, unused, undocumented, or exposed environment variables without ever printing, logging, or saving secret values.

## Key Features

- **Multi-language detection**: Detects literal and dynamic environment variable reads (recording only a `has_default` flag, never default values) across Python, JavaScript, TypeScript/TSX, Go, Ruby, Java, Kotlin, PHP, Rust, C#, and Shell using tree-sitter grammars with a literal-pattern fallback.
- **Broad declaration parsing**: Extracts declared variable keys from `.env` and example files, Docker Compose, Dockerfiles, Kubernetes manifests, GitHub Actions, GitLab CI, CircleCI, Terraform, Makefiles, `package.json` scripts, and Markdown tables.
- **Audit & exposure rules**: Reconciles usage vs. declarations (`R001`–`R018`), including tracked `.env` files, client-prefixed secrets, hard-coded defaults, and Dockerfile secret baking.
- **Generators & CI formats**: Generates grouped `.env.example`, JSON Schema, or `ENV.md` (dry-run by default), and outputs `terminal`, `json`, `markdown`, or `sarif` reports.

## Tech Stack

- **Language**: Python 3.9+
- **CLI & UI**: `typer`, `rich`
- **Parsing**: `tree-sitter` grammars, `pydantic`, `ruamel.yaml`, `python-hcl2`, `dockerfile-parse`, `pathspec`, `rapidfuzz`
- **Testing & Quality**: `pytest`, `pytest-cov`, `hypothesis`, `ruff`, `mypy`

## Prerequisites

- Python 3.9+

## Installation & Running

```bash
git clone https://github.com/TheAbhayAlgorithms/-ambit.git
cd -ambit
pip install -e ".[dev]"
ambit doctor
```

## Usage Examples

```bash
# Audit a project (terminal or SARIF)
ambit scan ./my-project
ambit check ./my-project --fail-on error --format sarif

# Preview or write a placeholder-only .env.example
ambit generate ./my-project
ambit generate ./my-project --output .env.example

# Compare two dotenv files by key names only
ambit diff .env.example .env.production.example
```

## Tests & Quality

```bash
ruff check .
mypy
pytest
```

## Folder Structure

```text
.
├── docs/                 # Rules (R001–R018), detectors, and privacy docs
├── src/                  # ambit Python package
├── tests/                # Unit, Hypothesis property, fuzz, perf, and canary tests
├── pyproject.toml        # Package metadata, scripts, ruff, mypy, pytest config
└── requirements.lock.txt # Pinned dependencies
```

## Documentation

- [Audit Rules (`R001`–`R018`)](./docs/RULES.md)
- [Language Detectors](./docs/DETECTORS.md)
- [Privacy Guarantees & Verification](./docs/PRIVACY.md)
- [Security Policy](./SECURITY.md)
- [Changelog](./CHANGELOG.md)

## Contributing

1. Fork the repository and create a feature branch.
2. Run `ruff check .`, `mypy`, and `pytest` before opening a pull request.

## License

[MIT](./LICENSE)
