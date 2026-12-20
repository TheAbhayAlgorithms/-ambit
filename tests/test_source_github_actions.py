"""Unit tests for the GitHub Actions declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.github_actions import GitHubActionsSource


def test_github_actions_extracts_env_secrets_and_vars(tmp_path: Path) -> None:
    """Verify GitHubActionsSource extracts env, secrets.*, and vars.* keys."""
    wf_dir = tmp_path / ".github" / "workflows"
    wf_dir.mkdir(parents=True)
    wf = wf_dir / "ci.yml"
    wf.write_text(
        "name: CI\n"
        "env:\n"
        "  GLOBAL_MODE: CANARY_GHA_9f3a\n"
        "jobs:\n"
        "  test:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - run: pytest\n"
        "        env:\n"
        "          API_KEY: ${{ secrets.DEPLOY_API_KEY }}\n"
        "          REGION: ${{ vars.DEPLOY_REGION }}\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = GitHubActionsSource().extract(
            ScannedFile(
                path=wf,
                relative_path=".github/workflows/ci.yml",
                kind=FileKind.CI,
            ),
            AmbitConfig(),
        )
        names = [d.name for d in decls]
        assert names == [
            "GLOBAL_MODE",
            "API_KEY",
            "REGION",
            "DEPLOY_API_KEY",
            "DEPLOY_REGION",
        ]
        assert "CANARY_GHA_9f3a" not in repr(decls)
    finally:
        output_guard.clear()
