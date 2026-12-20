"""Canary test framework for generating fake projects with planted secrets."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CanaryProject:
    """Fake project directory populated with planted canary secrets."""

    root: Path
    canaries: tuple[str, ...]


def create_canary_project(base_dir: Path, *, suffix: str = "9f3a") -> CanaryProject:
    """Generate a fake project containing canary secrets in multiple file types."""
    root = base_dir / "fake_canary_project"
    root.mkdir(parents=True, exist_ok=True)

    env_canary = f"CANARY_SECRET_ENV_{suffix}"
    code_canary = f"CANARY_SECRET_CODE_{suffix}"
    compose_canary = f"CANARY_SECRET_COMPOSE_{suffix}"
    docker_canary = f"CANARY_SECRET_DOCKER_{suffix}"
    tf_canary = f"CANARY_SECRET_TF_{suffix}"

    (root / ".env").write_text(
        f"API_KEY={env_canary}\nPORT=8080\n",
        encoding="utf-8",
    )
    (root / "app.py").write_text(
        f'import os\nSECRET = os.getenv("CODE_KEY", "{code_canary}")\n',
        encoding="utf-8",
    )
    (root / "docker-compose.yml").write_text(
        f"services:\n  web:\n    environment:\n      COMPOSE_TOKEN: {compose_canary}\n",
        encoding="utf-8",
    )
    (root / "Dockerfile").write_text(
        f"FROM python:3.11-slim\nENV DOCKER_TOKEN={docker_canary}\n",
        encoding="utf-8",
    )
    (root / "main.tf").write_text(
        f'variable "tf_token" {{\n  default = "{tf_canary}"\n}}\n',
        encoding="utf-8",
    )

    canaries = (env_canary, code_canary, compose_canary, docker_canary, tf_canary)
    return CanaryProject(root=root, canaries=canaries)


def assert_no_canary_in_text(text: str, canaries: Iterable[str]) -> None:
    """Assert that none of the planted canary secrets appear in ``text``."""
    for canary in canaries:
        assert canary not in text, "Canary secret leaked into output text"


def assert_no_canary_in_dir(output_dir: Path, canaries: Iterable[str]) -> None:
    """Assert that no file under ``output_dir`` contains any planted canary."""
    for path in output_dir.rglob("*"):
        if path.is_file():
            content = path.read_text(encoding="utf-8", errors="ignore")
            assert_no_canary_in_text(content, canaries)
