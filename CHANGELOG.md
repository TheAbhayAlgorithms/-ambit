# Changelog

All notable changes to Ambit are documented in this file.

## [0.1.0] - 2026-12-21

### Added
- Value-blind core (`src/ambit/valueblind/`): key-only dotenv tokenizer, `ValueMeta`, `Redacted`, and structural no-value-field tests.
- Privacy & safety guards (`src/ambit/privacy/`): `OutputGuard` leak tripwire, `netguard` socket tripwire, `0600` owner-only permissions, elevated-rights refusal, and exception sanitisation.
- Scope-confined project walker (`src/ambit/core/`) with credential-location denylist, symlink safety, `.gitignore` matching, size/binary limits, Pydantic config, and fingerprint baselines.
- Pinned tree-sitter language detectors for Python, JavaScript, TypeScript/TSX, Go, Ruby, Java, Kotlin, PHP, Rust, C#, and Shell, plus safe literal fallback.
- Safe declaration sources for `.env*`, Compose, Dockerfile, Kubernetes, GitHub Actions, GitLab CI, CircleCI, Terraform, Makefile, `package.json`, and Markdown docs tables.
- Reconciliation engine (`R001`–`R007`, `R014`, `R015`, `R017`) and exposure checks (`R008`–`R013`, `R016`, `R018`).
- Placeholder-only `.env.example`, `ENV.md`, and JSON Schema generators with dry-run default.
- Terminal, JSON, Markdown, and SARIF 2.1.0 reporters, CI `--fail-on` exit codes, `ambit doctor`, `ambit init`, `ambit explain`, `ambit diff`, and `ambit completion`.
