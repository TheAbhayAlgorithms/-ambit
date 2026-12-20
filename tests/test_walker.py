"""Integration tests for walk_project on generated fake projects."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, walk_project


def test_walk_project_discovers_sources_and_skips_unsafe_targets(tmp_path: Path) -> None:
    """Verify walk_project classifies project files and skips ignored/unsafe ones."""
    project = tmp_path / "fake_repo"
    project.mkdir()

    (project / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (project / ".env").write_text("API_KEY=CANARY_FAKE_9f3a\n", encoding="utf-8")
    (project / "app.py").write_text("import os\n", encoding="utf-8")
    (project / "Dockerfile").write_text("FROM python:3.11\n", encoding="utf-8")
    (project / "docker-compose.yml").write_text("services: {}\n", encoding="utf-8")
    (project / "ignored.log").write_text("ignore me\n", encoding="utf-8")
    (project / "blob.bin").write_bytes(b"\x00\x01\x02")
    (project / "huge.py").write_text("x = 1\n" * 100, encoding="utf-8")

    # Fake credential dir inside project must be skipped
    fake_ssh = project / ".ssh"
    fake_ssh.mkdir()
    (fake_ssh / "id_ed25519").write_text("FAKE_KEY", encoding="utf-8")

    # Escaping symlink must be skipped
    outside = tmp_path / "outside.py"
    outside.write_text("y = 2\n", encoding="utf-8")
    (project / "link.py").symlink_to(outside)

    cfg = AmbitConfig(max_file_bytes=200)
    result = walk_project(project, cfg)

    by_rel = {f.relative_path: f for f in result.files}
    assert ".env" in by_rel
    assert by_rel[".env"].kind == FileKind.DOTENV
    assert by_rel["app.py"].kind == FileKind.SOURCE
    assert by_rel["app.py"].language == "python"
    assert by_rel["Dockerfile"].kind == FileKind.DOCKERFILE
    assert by_rel["docker-compose.yml"].kind == FileKind.COMPOSE

    assert "ignored.log" not in by_rel
    assert "blob.bin" not in by_rel
    assert "huge.py" not in by_rel
    assert "link.py" not in by_rel
    assert ".ssh/id_ed25519" not in by_rel
    assert result.skipped_count >= 5
