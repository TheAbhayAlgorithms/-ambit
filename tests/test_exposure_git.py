"""Unit tests for R009 (git tracked env) and R010 (ungitignored env)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from ambit.core import walk_project
from ambit.exposure.git_rules import (
    check_r009_tracked_env_files,
    check_r010_ungitignored_env_files,
)


def test_r009_and_r010_detect_tracked_and_ungitignored_env_files(tmp_path: Path) -> None:
    """Verify R009 and R010 flag tracked/ungitignored .env but ignore .env.example."""
    repo = tmp_path / "fake_git_repo"
    repo.mkdir()
    subprocess.run(["git", "-C", str(repo), "init"], check=True, capture_output=True)

    (repo / ".env").write_text("SECRET=CANARY_GIT_9f3a\n", encoding="utf-8")
    (repo / ".env.example").write_text("SECRET=placeholder\n", encoding="utf-8")
    subprocess.run(
        ["git", "-C", str(repo), "add", ".env", ".env.example"],
        check=True,
        capture_output=True,
    )

    walk = walk_project(repo)
    r009 = check_r009_tracked_env_files(repo, walk.files)
    r010 = check_r010_ungitignored_env_files(repo, walk.files)

    assert [f.file_path for f in r009] == [".env"]
    assert [f.file_path for f in r010] == [".env"]
