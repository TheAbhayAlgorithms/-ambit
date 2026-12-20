# Ambit

A value-blind environment variable auditor for the terminal.

## Overview

Ambit scans source code and configuration files, compares what the code uses
against what the project declares, and reports missing, unused, undocumented,
or exposed environment variables without ever printing, logging, or saving
secret values.

## Supported Languages

Ambit detects literal and dynamic environment variable reads (and records only a
`has_default` flag, never default values) across:
Python, JavaScript, TypeScript/TSX, Go, Ruby, Java, Kotlin, PHP, Rust, C#, and Shell.
Parsing uses pinned, pre-installed tree-sitter grammars with a safe literal-pattern fallback.

## Declaration Sources

Ambit extracts declared variable keys (never values) from `.env` and example files,
Docker Compose, Dockerfiles (`ENV`/`ARG`), Kubernetes manifests (keys only for `Secret` and `ConfigMap`),
GitHub Actions (`env`, `secrets.*`, `vars.*`), GitLab CI, CircleCI, Terraform (`.tf`/`.tfvars`),
Makefiles, `package.json` scripts, and Markdown documentation tables.

## Analysis Rules

Ambit reconciles code usage against declarations with `R001`–`R007` (missing, unused,
undocumented, example gaps, duplicates, naming, near-miss typos), `R014` (empty required values),
`R015` (key-only environment drift), and `R017` (undeclared CI/Compose/Kubernetes references).

## Exposure & Leak Checks

Ambit also checks for `R008` (secret-looking names behind client prefixes), `R009`/`R010`
(real `.env` files tracked by git or missing from `.gitignore`), `R011` (token-like shapes in
example files), `R012` (hard-coded secret defaults), `R013` (whole-environment dumps),
`R016` (Dockerfile `ENV`/`ARG` secret baking), and `R018` (deprecated annotations).

## Generators

`ambit generate PATH` renders a grouped, commented `.env.example` (or JSON Schema with `--schema`),
and `ambit docs PATH` renders `ENV.md`. Both default to dry-run and require `--output NEW_PATH`
to write a brand new `0600` file (never overwriting existing files or `.env*` targets).

## Reporters & CI

`ambit scan PATH` and `ambit check PATH` support `--format` (`terminal`, `json`, `markdown`, `sarif`),
`--output` (`0600` new file), `--fail-on` (`info`, `warning`, `error`, `critical`), `--baseline`,
and `--hide-low-confidence`. `ambit baseline PATH` saves accepted finding fingerprints, and
`ambit diff FILE_A FILE_B` compares two dotenv files by key names only.

## CLI Commands

- `ambit scan PATH` / `ambit check PATH` — audit project and fail CI on severity threshold
- `ambit generate PATH` / `ambit docs PATH` — generate `.env.example`, `ENV.md`, or JSON Schema (dry-run default)
- `ambit diff FILE_A FILE_B` — compare two dotenv files by key names only
- `ambit baseline PATH` — save accepted finding fingerprints
- `ambit explain RULE` — inspect rule details and remediation
- `ambit init [PATH]` — create a default `.ambit.json` config (`0600`, never overwrites)
- `ambit completion [bash|zsh|fish]` — print shell completion setup
- `ambit doctor` / `ambit version` — run privacy/grammar self-checks and show version

## Quality & Verification

- `ruff check .` — lint and formatting
- `mypy` (`strict = true`) — static type checking
- `pytest` (`--cov=ambit --cov-fail-under=85`) — unit, Hypothesis property, fuzz, perf, and canary tests
- `ambit doctor` — runtime privacy guard, grammar, permission, and privilege checks

## Quick Demo

```bash
# Install isolated via pipx
pipx install ambit

# Verify privacy guards, grammars, and permissions
ambit doctor

# Audit a project (terminal or SARIF)
ambit scan ./my-project
ambit check ./my-project --fail-on error --format sarif

# Preview a placeholder-only .env.example (dry-run by default)
ambit generate ./my-project
ambit generate ./my-project --output .env.example
```

## Documentation

- [Audit Rules (`R001`–`R018`)](docs/RULES.md)
- [Language Detectors](docs/DETECTORS.md)
- [Privacy Guarantees & Verification](docs/PRIVACY.md)
- [Security Policy](SECURITY.md)
- [Changelog](CHANGELOG.md)

## Status

`0.1.0` — Ready for release.
