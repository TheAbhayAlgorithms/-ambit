"""Canary tests for .env.example, ENV.md, and schema generators."""

from __future__ import annotations

from pathlib import Path

from ambit.generate import generate_env_example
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
