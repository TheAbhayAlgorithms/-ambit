"""Safe, placeholder-only file generators for Ambit."""

from __future__ import annotations

from ambit.generate.env_docs import generate_env_docs
from ambit.generate.env_example import VariableSpec, build_variable_specs, generate_env_example
from ambit.generate.grouping import GROUP_ORDER, classify_variable_group
from ambit.generate.models import GeneratedFile
from ambit.generate.placeholders import infer_placeholder
from ambit.generate.schema import generate_env_schema
from ambit.generate.writer import write_generated_file

__all__ = [
    "GROUP_ORDER",
    "GeneratedFile",
    "VariableSpec",
    "build_variable_specs",
    "classify_variable_group",
    "generate_env_docs",
    "generate_env_example",
    "generate_env_schema",
    "infer_placeholder",
    "write_generated_file",
]
