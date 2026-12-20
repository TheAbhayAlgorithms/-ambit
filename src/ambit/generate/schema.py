"""JSON Schema generator for environment variables (never includes values)."""

from __future__ import annotations

import json
from typing import Any

from ambit.core.findings import VariableDeclaration, VariableUse
from ambit.generate.env_example import build_variable_specs
from ambit.generate.models import GeneratedFile


def generate_env_schema(
    uses: tuple[VariableUse, ...],
    declarations: tuple[VariableDeclaration, ...],
) -> GeneratedFile:
    """Render a JSON Schema describing expected environment variables."""
    specs = build_variable_specs(uses, declarations)
    properties: dict[str, dict[str, Any]] = {}
    required: list[str] = []

    for spec in specs:
        properties[spec.name] = {
            "type": "string",
            "description": f"Group: {spec.group}",
            "examples": [spec.placeholder],
        }
        if spec.required:
            required.append(spec.name)

    schema: dict[str, Any] = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Ambit Environment Schema",
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": True,
    }
    return GeneratedFile(
        target_hint="env.schema.json",
        rendered_text=json.dumps(schema, indent=2) + "\n",
        variable_count=len(specs),
    )
