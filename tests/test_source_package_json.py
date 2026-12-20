"""Unit tests for the package.json scripts declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.package_json import PackageJsonSource


def test_package_json_extracts_script_env_vars_without_values(tmp_path: Path) -> None:
    """Verify PackageJsonSource extracts inline and referenced script env vars."""
    pkg = tmp_path / "package.json"
    pkg.write_text(
        '{\n'
        '  "name": "fake-web",\n'
        '  "scripts": {\n'
        '    "start": "NODE_ENV=production API_TOKEN=CANARY_PKG_9f3a node server.js $EXTRA_FLAG"\n'
        "  }\n"
        "}\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = PackageJsonSource().extract(
            ScannedFile(path=pkg, relative_path="package.json", kind=FileKind.PACKAGE_JSON),
            AmbitConfig(),
        )
        assert [d.name for d in decls] == ["NODE_ENV", "API_TOKEN", "EXTRA_FLAG"]
        assert "CANARY_PKG_9f3a" not in repr(decls)
    finally:
        output_guard.clear()
