"""Unit tests for the ENV.md Markdown generator."""

from __future__ import annotations

from ambit.core import VariableDeclaration, VariableUse
from ambit.generate.env_docs import generate_env_docs


def test_generate_env_docs_renders_markdown_table() -> None:
    """Verify generate_env_docs outputs a valid Markdown table with placeholders."""
    uses = (
        VariableUse(
            name="DATABASE_URL",
            file_path="db.py",
            line_number=1,
            access_style="os.environ[]",
            has_default=False,
        ),
    )
    decls = (
        VariableDeclaration(
            name="PORT",
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
        ),
    )
    doc = generate_env_docs(uses, decls)
    assert doc.target_hint == "ENV.md"
    assert doc.variable_count == 2
    assert "| `DATABASE_URL` | Database & Cache | yes |" in doc.rendered_text
    assert "| `PORT` | Server & Network | no | `8080` |" in doc.rendered_text
