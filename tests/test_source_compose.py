"""Unit tests for the Docker Compose declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.compose import ComposeSource, extract_compose_env_files


def test_compose_source_extracts_dict_list_and_env_file(tmp_path: Path) -> None:
    """Verify ComposeSource extracts dict/list env keys without leaking values."""
    compose = tmp_path / "docker-compose.yml"
    compose.write_text(
        "services:\n"
        "  api:\n"
        "    env_file:\n"
        "      - .env\n"
        "    environment:\n"
        "      API_SECRET: CANARY_COMPOSE_9f3a\n"
        "      PORT: 8080\n"
        "  worker:\n"
        "    environment:\n"
        "      - WORKER_KEY=CANARY_WORKER_9f3a\n"
        "      - PASSTHROUGH_VAR\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = ComposeSource().extract(
            ScannedFile(path=compose, relative_path="docker-compose.yml", kind=FileKind.COMPOSE),
            AmbitConfig(),
        )
        assert [d.name for d in decls] == [
            "API_SECRET",
            "PORT",
            "WORKER_KEY",
            "PASSTHROUGH_VAR",
        ]
        assert "CANARY_COMPOSE_9f3a" not in repr(decls)
        assert "CANARY_WORKER_9f3a" not in repr(decls)
        assert extract_compose_env_files(compose.read_text(encoding="utf-8")) == (".env",)
    finally:
        output_guard.clear()
