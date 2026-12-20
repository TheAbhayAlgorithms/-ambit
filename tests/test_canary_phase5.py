"""Canary tests proving declaration sources never leak planted secret values."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources import (
    CircleCISource,
    ComposeSource,
    DockerfileSource,
    DocsTableSource,
    DotenvSource,
    GitHubActionsSource,
    GitLabCISource,
    KubernetesSource,
    MakefileSource,
    PackageJsonSource,
    TerraformSource,
)
from canary import assert_no_canary_in_text


def test_canary_dotenv_compose_dockerfile(tmp_path: Path) -> None:
    """Verify Dotenv, Compose, and Dockerfile never leak planted canary secrets."""
    canary = "CANARY_SRC_9f3a"
    env_f = tmp_path / ".env"
    env_f.write_text(f"A={canary}\n", encoding="utf-8")
    comp_f = tmp_path / "docker-compose.yml"
    comp_f.write_text(f"services:\n  app:\n    environment:\n      B: {canary}\n", encoding="utf-8")
    dock_f = tmp_path / "Dockerfile"
    dock_f.write_text(f"FROM alpine\nENV C={canary}\n", encoding="utf-8")

    output_guard.clear()
    try:
        d1 = DotenvSource().extract(
            ScannedFile(path=env_f, relative_path=".env", kind=FileKind.DOTENV),
            AmbitConfig(),
        )
        d2 = ComposeSource().extract(
            ScannedFile(path=comp_f, relative_path="docker-compose.yml", kind=FileKind.COMPOSE),
            AmbitConfig(),
        )
        d3 = DockerfileSource().extract(
            ScannedFile(path=dock_f, relative_path="Dockerfile", kind=FileKind.DOCKERFILE),
            AmbitConfig(),
        )
        assert_no_canary_in_text(repr((d1, d2, d3)), [canary])
    finally:
        output_guard.clear()


def test_canary_k8s_and_ci_sources(tmp_path: Path) -> None:
    """Verify Kubernetes, GitHub Actions, GitLab, and CircleCI never leak canaries."""
    canary = "CANARY_CI_9f3b"
    k8s = tmp_path / "k8s.yaml"
    k8s.write_text(f"apiVersion: v1\nkind: Secret\nstringData:\n  K: {canary}\n", encoding="utf-8")

    wf_dir = tmp_path / ".github" / "workflows"
    wf_dir.mkdir(parents=True)
    gha = wf_dir / "ci.yml"
    gha.write_text(f"env:\n  G: {canary}\n", encoding="utf-8")

    gl = tmp_path / ".gitlab-ci.yml"
    gl.write_text(f"variables:\n  L: {canary}\n", encoding="utf-8")

    cc_dir = tmp_path / ".circleci"
    cc_dir.mkdir()
    cc = cc_dir / "config.yml"
    cc.write_text(f"jobs:\n  b:\n    environment:\n      C: {canary}\n", encoding="utf-8")

    output_guard.clear()
    try:
        res = (
            KubernetesSource().extract(
                ScannedFile(path=k8s, relative_path="k8s.yaml", kind=FileKind.KUBERNETES),
                AmbitConfig(),
            ),
            GitHubActionsSource().extract(
                ScannedFile(path=gha, relative_path=".github/workflows/ci.yml", kind=FileKind.CI),
                AmbitConfig(),
            ),
            GitLabCISource().extract(
                ScannedFile(path=gl, relative_path=".gitlab-ci.yml", kind=FileKind.CI),
                AmbitConfig(),
            ),
            CircleCISource().extract(
                ScannedFile(path=cc, relative_path=".circleci/config.yml", kind=FileKind.CI),
                AmbitConfig(),
            ),
        )
        assert_no_canary_in_text(repr(res), [canary])
    finally:
        output_guard.clear()


def test_canary_tf_make_pkg_docs_sources(tmp_path: Path) -> None:
    """Verify Terraform, Makefile, package.json, and docs never leak canaries."""
    canary = "CANARY_MISC_9f3c"
    tf = tmp_path / "main.tf"
    tf.write_text(f'variable "t" {{ default = "{canary}" }}\n', encoding="utf-8")
    mf = tmp_path / "Makefile"
    mf.write_text(f"M := {canary}\n", encoding="utf-8")
    pkg = tmp_path / "package.json"
    pkg.write_text(f'{{"scripts":{{"s":"P={canary} node a.js"}}}}', encoding="utf-8")
    doc = tmp_path / "README.md"
    doc.write_text(f"| Var | Val |\n| --- | --- |\n| D | {canary} |\n", encoding="utf-8")

    output_guard.clear()
    try:
        res = (
            TerraformSource().extract(
                ScannedFile(path=tf, relative_path="main.tf", kind=FileKind.TERRAFORM),
                AmbitConfig(),
            ),
            MakefileSource().extract(
                ScannedFile(path=mf, relative_path="Makefile", kind=FileKind.MAKEFILE),
                AmbitConfig(),
            ),
            PackageJsonSource().extract(
                ScannedFile(path=pkg, relative_path="package.json", kind=FileKind.PACKAGE_JSON),
                AmbitConfig(),
            ),
            DocsTableSource().extract(
                ScannedFile(path=doc, relative_path="README.md", kind=FileKind.DOCS),
                AmbitConfig(),
            ),
        )
        assert_no_canary_in_text(repr(res), [canary])
    finally:
        output_guard.clear()
