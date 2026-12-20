"""Fuzz tests for language detectors and declaration sources on malformed inputs."""

from __future__ import annotations

from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.detectors import GoDetector, JavaScriptDetector, PythonDetector
from ambit.sources import ComposeSource, PackageJsonSource, TerraformSource


@given(payload=st.text(min_size=0, max_size=300))
@settings(max_examples=40)
def test_fuzz_detectors_never_crash_on_arbitrary_text(payload: str) -> None:
    """Fuzz: Python, JS, and Go detectors never raise on arbitrary text."""
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        cfg = AmbitConfig()
        for fname, lang, det in (
            ("fuzz.py", "python", PythonDetector()),
            ("fuzz.js", "javascript", JavaScriptDetector()),
            ("fuzz.go", "go", GoDetector()),
        ):
            target = root / fname
            target.write_text(payload, encoding="utf-8", errors="ignore")
            sf = ScannedFile(
                path=target,
                relative_path=fname,
                kind=FileKind.SOURCE,
                language=lang,
                size_bytes=target.stat().st_size,
            )
            res = det.detect(sf, cfg)
            assert isinstance(res, tuple)


@given(payload=st.text(min_size=0, max_size=300))
@settings(max_examples=40)
def test_fuzz_sources_never_crash_on_arbitrary_text(payload: str) -> None:
    """Fuzz: Compose, Terraform, and package.json sources never crash on fuzz text."""
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as tmp_dir:
        root = Path(tmp_dir)
        cfg = AmbitConfig()
        for fname, kind, src in (
            ("docker-compose.yml", FileKind.COMPOSE, ComposeSource()),
            ("main.tf", FileKind.TERRAFORM, TerraformSource()),
            ("package.json", FileKind.PACKAGE_JSON, PackageJsonSource()),
        ):
            target = root / fname
            target.write_text(payload, encoding="utf-8", errors="ignore")
            sf = ScannedFile(
                path=target,
                relative_path=fname,
                kind=kind,
                size_bytes=target.stat().st_size,
            )
            res = src.extract(sf, cfg)
            assert isinstance(res, tuple)
