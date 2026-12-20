"""Unit tests for R016 (Dockerfile ENV/ARG secret baking)."""

from __future__ import annotations

from ambit.core import VariableDeclaration
from ambit.exposure.dockerfile_bake import check_r016_dockerfile_secret_baking


def test_r016_flags_secret_in_dockerfile_env_or_arg() -> None:
    """Verify R016 flags secret-looking ENV/ARG and ignores benign ones."""
    decls = (
        VariableDeclaration(
            name="NPM_TOKEN",
            source_kind="dockerfile_arg",
            file_path="Dockerfile",
            line_number=2,
        ),
        VariableDeclaration(
            name="APP_PORT",
            source_kind="dockerfile_env",
            file_path="Dockerfile",
            line_number=3,
        ),
    )
    findings = check_r016_dockerfile_secret_baking(decls)
    assert [f.variable_name for f in findings] == ["NPM_TOKEN"]
    assert findings[0].rule_id == "R016"
