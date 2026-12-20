"""Safety tests for malformed YAML, HCL, JSON, and oversized source files."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.sources import (
    ComposeSource,
    KubernetesSource,
    PackageJsonSource,
    TerraformSource,
)


def test_malformed_configs_return_empty_without_crashing(tmp_path: Path) -> None:
    """Verify malformed YAML, HCL2, and JSON files fail safely."""
    bad_yaml = tmp_path / "docker-compose.yml"
    bad_yaml.write_text("services:\n  web: [unclosed\n", encoding="utf-8")
    bad_tf = tmp_path / "bad.tf"
    bad_tf.write_text('variable "x" { broken == !!', encoding="utf-8")
    bad_json = tmp_path / "package.json"
    bad_json.write_text("{not valid json", encoding="utf-8")

    assert ComposeSource().extract(
        ScannedFile(path=bad_yaml, relative_path="docker-compose.yml", kind=FileKind.COMPOSE),
        AmbitConfig(),
    ) == ()
    assert KubernetesSource().extract(
        ScannedFile(path=bad_yaml, relative_path="k8s.yaml", kind=FileKind.KUBERNETES),
        AmbitConfig(),
    ) == ()
    assert TerraformSource().extract(
        ScannedFile(path=bad_tf, relative_path="bad.tf", kind=FileKind.TERRAFORM),
        AmbitConfig(),
    ) == ()
    assert PackageJsonSource().extract(
        ScannedFile(path=bad_json, relative_path="package.json", kind=FileKind.PACKAGE_JSON),
        AmbitConfig(),
    ) == ()
