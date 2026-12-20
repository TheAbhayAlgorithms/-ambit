"""Canary tests for .env.example, ENV.md, and schema generators."""

from __future__ import annotations

from pathlib import Path

from ambit.generate import generate_env_docs, generate_env_example, generate_env_schema
from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline
from canary import assert_no_canary_in_text, create_canary_project


def test_canary_env_example_generator(tmp_path: Path) -> None:
    """Verify generated .env.example contains zero planted canary values."""
    project = create_canary_project(tmp_path, suffix="gen_9f3a")
    output_guard.clear()
    try:
        result = build_default_pipeline().run(project.root)
        gen = generate_env_example(result.uses, result.declarations)
        assert gen.variable_count >= 2
        assert_no_canary_in_text(gen.rendered_text, project.canaries)
    finally:
        output_guard.clear()


def test_canary_env_docs_and_schema_generators(tmp_path: Path) -> None:
    """Verify generated ENV.md and env.schema.json contain zero canary values."""
    project = create_canary_project(tmp_path, suffix="docs_9f3b")
    output_guard.clear()
    try:
        result = build_default_pipeline().run(project.root)
        doc = generate_env_docs(result.uses, result.declarations)
        schema = generate_env_schema(result.uses, result.declarations)
        assert_no_canary_in_text(doc.rendered_text, project.canaries)
        assert_no_canary_in_text(schema.rendered_text, project.canaries)
    finally:
        output_guard.clear()
