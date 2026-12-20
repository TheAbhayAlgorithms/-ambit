"""Canary tests proving declaration sources never leak planted secret values."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources import ComposeSource, DockerfileSource, DotenvSource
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
