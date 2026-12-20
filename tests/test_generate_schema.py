"""Unit tests for the environment JSON Schema generator."""

from __future__ import annotations

import json

from ambit.core import VariableDeclaration, VariableUse
from ambit.generate.schema import generate_env_schema


def test_generate_env_schema_outputs_valid_json_schema() -> None:
    """Verify generate_env_schema emits valid JSON Schema with required keys."""
    uses = (
        VariableUse(
            name="API_SECRET",
            file_path="app.py",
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
    gen = generate_env_schema(uses, decls)
    parsed = json.loads(gen.rendered_text)
    assert parsed["required"] == ["API_SECRET"]
    assert set(parsed["properties"]) == {"API_SECRET", "PORT"}
    assert parsed["properties"]["PORT"]["examples"] == ["8080"]
