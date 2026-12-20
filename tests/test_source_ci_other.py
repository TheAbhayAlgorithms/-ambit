"""Unit tests for GitLab CI and CircleCI declaration sources."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.circleci import CircleCISource
from ambit.sources.gitlab_ci import GitLabCISource


def test_gitlab_and_circleci_sources_drop_values(tmp_path: Path) -> None:
    """Verify GitLabCISource and CircleCISource extract keys only."""
    gl = tmp_path / ".gitlab-ci.yml"
    gl.write_text(
        "variables:\n"
        "  GL_TOKEN: CANARY_GITLAB_9f3a\n"
        "test:\n"
        "  variables:\n"
        "    JOB_ENV: staging\n",
        encoding="utf-8",
    )

    cc_dir = tmp_path / ".circleci"
    cc_dir.mkdir()
    cc = cc_dir / "config.yml"
    cc.write_text(
        "jobs:\n"
        "  build:\n"
        "    environment:\n"
        "      CC_SECRET: CANARY_CIRCLE_9f3a\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        gl_decls = GitLabCISource().extract(
            ScannedFile(path=gl, relative_path=".gitlab-ci.yml", kind=FileKind.CI),
            AmbitConfig(),
        )
        cc_decls = CircleCISource().extract(
            ScannedFile(path=cc, relative_path=".circleci/config.yml", kind=FileKind.CI),
            AmbitConfig(),
        )

        assert [d.name for d in gl_decls] == ["GL_TOKEN", "JOB_ENV"]
        assert [d.name for d in cc_decls] == ["CC_SECRET"]
        assert "CANARY_GITLAB_9f3a" not in repr(gl_decls)
        assert "CANARY_CIRCLE_9f3a" not in repr(cc_decls)
    finally:
        output_guard.clear()
