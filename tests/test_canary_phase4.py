"""Canary tests proving language detectors never leak default values."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors import (
    CSharpDetector,
    GoDetector,
    JavaDetector,
    JavaScriptDetector,
    KotlinDetector,
    PhpDetector,
    PythonDetector,
    RubyDetector,
    RustDetector,
    ShellDetector,
    TypeScriptDetector,
    scan_literal_fallback,
)
from canary import assert_no_canary_in_text


def _scan(tmp_path: Path, name: str, lang: str, code: str, detector: object) -> str:
    path = tmp_path / name
    path.write_text(code, encoding="utf-8")
    sf = ScannedFile(
        path=path,
        relative_path=name,
        kind=FileKind.SOURCE,
        language=lang,
        size_bytes=path.stat().st_size,
    )
    uses = detector.detect(sf, AmbitConfig())  # type: ignore[attr-defined]
    return repr(uses)


def test_canary_never_leaks_in_python_js_ts_go(tmp_path: Path) -> None:
    """Verify default canary values in Python, JS, TS, and Go never appear in output."""
    canary = "CANARY_DEFAULT_9f3a"
    samples = [
        ("a.py", "python", f'import os\nx = os.getenv("K", "{canary}")\n', PythonDetector()),
        ("a.js", "javascript", f'const x = process.env.K || "{canary}";\n', JavaScriptDetector()),
        ("a.ts", "typescript", f'const x = process.env.K ?? "{canary}";\n', TypeScriptDetector()),
        (
            "a.go",
            "go",
            f'package main\ntype C struct {{ K string `env:"K" envDefault:"{canary}"` }}\n',
            GoDetector(),
        ),
    ]
    for name, lang, code, detector in samples:
        out = _scan(tmp_path, name, lang, code, detector)
        assert "K" in out
        assert_no_canary_in_text(out, [canary])


def test_canary_never_leaks_in_ruby_java_kotlin_php(tmp_path: Path) -> None:
    """Verify default canary values in Ruby, Java, Kotlin, and PHP never leak."""
    canary = "CANARY_DEFAULT_9f3b"
    samples = [
        ("a.rb", "ruby", f'x = ENV.fetch("K", "{canary}")\n', RubyDetector()),
        ("A.java", "java", f'class A {{ @Value("${{K:{canary}}}") String x; }}\n', JavaDetector()),
        ("A.kt", "kotlin", f'val x = System.getenv("K") ?: "{canary}"\n', KotlinDetector()),
        ("a.php", "php", f'<?php $x = env("K", "{canary}");\n', PhpDetector()),
    ]
    for name, lang, code, detector in samples:
        out = _scan(tmp_path, name, lang, code, detector)
        assert "K" in out
        assert_no_canary_in_text(out, [canary])


def test_canary_never_leaks_in_rust_csharp_shell(tmp_path: Path) -> None:
    """Verify default canary values in Rust, C#, and Shell never leak."""
    canary = "CANARY_DEFAULT_9f3c"
    samples = [
        (
            "a.rs",
            "rust",
            f'fn f(){{ let _ = std::env::var("K").unwrap_or("{canary}".into()); }}\n',
            RustDetector(),
        ),
        (
            "A.cs",
            "csharp",
            f'class A{{ string x = Environment.GetEnvironmentVariable("K") ?? "{canary}"; }}\n',
            CSharpDetector(),
        ),
        ("a.sh", "shell", f'echo "${{K:-{canary}}}"\n', ShellDetector()),
    ]
    for name, lang, code, detector in samples:
        out = _scan(tmp_path, name, lang, code, detector)
        assert "K" in out
        assert_no_canary_in_text(out, [canary])


def test_canary_never_leaks_in_literal_fallback() -> None:
    """Verify literal fallback scanner never leaks default canary values."""
    canary = "CANARY_FALLBACK_9f3d"
    code = f'val = os.getenv("K", "{canary}")\n'
    uses = scan_literal_fallback("fallback.py", code)
    out = repr(uses)
    assert "K" in out
    assert_no_canary_in_text(out, [canary])
