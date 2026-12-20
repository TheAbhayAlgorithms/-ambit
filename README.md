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

## Status

Under active development (Phase 4: Language Detectors).
