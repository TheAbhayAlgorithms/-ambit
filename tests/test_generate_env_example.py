"""Unit tests for the .env.example generator."""

from __future__ import annotations

from ambit.core import VariableDeclaration, VariableUse
from ambit.generate.env_example import generate_env_example
from ambit.valueblind import classify_value


def test_generate_env_example_groups_comments_and_never_copies_values() -> None:
    """Verify .env.example output is grouped, commented, and placeholder-only."""
    canary = "CANARY_GEN_9f3a"
    uses = (
        VariableUse(
            name="DATABASE_URL",
            file_path="db.py",
            line_number=1,
            access_style="os.environ[]",
            has_default=False,
        ),
        VariableUse(
            name="PORT",
            file_path="app.py",
            line_number=2,
            access_style="os.getenv",
            has_default=True,
        ),
    )
    decls = (
        VariableDeclaration(
            name="API_SECRET",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value(canary),
        ),
    )

    generated = generate_env_example(uses, decls)
    assert generated.variable_count == 3
    assert "# --- Database & Cache ---" in generated.rendered_text
    assert "# --- Authentication & Secrets ---" in generated.rendered_text
    assert "DATABASE_URL=postgresql://" in generated.rendered_text
    assert "PORT=8080" in generated.rendered_text
    assert "API_SECRET=your_api_secret_here" in generated.rendered_text
    assert canary not in generated.rendered_text
