"""Safe literal-pattern fallback scanner when a tree-sitter grammar is unavailable."""

from __future__ import annotations

import re

from ambit.core.findings import VariableUse

_LITERAL_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "python_env",
        re.compile(r"""os\.(?:getenv|environ\.get)\(\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]"""),
    ),
    ("python_environ", re.compile(r"""os\.environ\[\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]\s*\]""")),
    ("js_process_env", re.compile(r"""process\.env\.([A-Za-z_][A-Za-z0-9_]*)""")),
    (
        "js_process_bracket",
        re.compile(r"""process\.env\[\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]\s*\]"""),
    ),
    ("go_env", re.compile(r"""os\.(?:Getenv|LookupEnv)\(\s*"([A-Za-z_][A-Za-z0-9_]*)"\s*\)""")),
    ("ruby_env", re.compile(r"""ENV(?:\.fetch)?\[\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]""")),
    ("java_getenv", re.compile(r"""System\.getenv\(\s*"([A-Za-z_][A-Za-z0-9_]*)"\s*\)""")),
    ("php_getenv", re.compile(r"""\b(?:getenv|env)\(\s*['"]([A-Za-z_][A-Za-z0-9_]*)['"]""")),
    (
        "rust_env",
        re.compile(r"""(?:std::env::var|env!|option_env!)\(\s*"([A-Za-z_][A-Za-z0-9_]*)"\s*\)"""),
    ),
    ("csharp_env", re.compile(r"""GetEnvironmentVariable\(\s*"([A-Za-z_][A-Za-z0-9_]*)"\s*\)""")),
)


def scan_literal_fallback(file_path: str, text: str) -> tuple[VariableUse, ...]:
    """Scan ``text`` for literal environment variable reads without a grammar."""
    results: list[VariableUse] = []
    seen: set[tuple[str, int]] = set()
    for line_no, line in enumerate(text.splitlines(), start=1):
        for style, pattern in _LITERAL_PATTERNS:
            for match in pattern.finditer(line):
                key = (match.group(1), line_no)
                if key in seen:
                    continue
                seen.add(key)
                results.append(
                    VariableUse(
                        name=match.group(1),
                        file_path=file_path,
                        line_number=line_no,
                        access_style=f"fallback:{style}",
                        has_default=False,
                        is_dynamic=False,
                        confidence=0.7,
                    )
                )
    return tuple(results)
