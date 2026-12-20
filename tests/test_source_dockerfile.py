"""Unit tests for the Dockerfile declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.dockerfile import DockerfileSource


def test_dockerfile_source_extracts_env_and_arg_without_values(tmp_path: Path) -> None:
    """Verify DockerfileSource extracts ENV/ARG keys and drops values."""
    df = tmp_path / "Dockerfile"
    df.write_text(
        "FROM python:3.11-slim\n"
        "ARG BUILD_TOKEN=CANARY_ARG_9f3a\n"
        "ARG OPTIONAL_FLAG\n"
        'ENV PORT=8080 SECRET_KEY="CANARY_ENV_9f3a"\n'
        "ENV LEGACY_HOST localhost\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = DockerfileSource().extract(
            ScannedFile(path=df, relative_path="Dockerfile", kind=FileKind.DOCKERFILE),
            AmbitConfig(),
        )
        assert [d.name for d in decls] == [
            "BUILD_TOKEN",
            "OPTIONAL_FLAG",
            "PORT",
            "SECRET_KEY",
            "LEGACY_HOST",
        ]
        assert "CANARY_ARG_9f3a" not in repr(decls)
        assert "CANARY_ENV_9f3a" not in repr(decls)
    finally:
        output_guard.clear()
