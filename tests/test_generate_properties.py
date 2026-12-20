"""Hypothesis property tests proving generators never reproduce input values."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from ambit.core import VariableDeclaration
from ambit.generate import generate_env_docs, generate_env_example, generate_env_schema
from ambit.valueblind import classify_value

_VAR_NAME_ST = st.from_regex(r"[A-Z][A-Z0-9_]{2,14}", fullmatch=True)
_SECRET_VAL_ST = st.from_regex(r"CANARY_[A-Za-z0-9]{6,20}", fullmatch=True)


@given(var_name=_VAR_NAME_ST, secret_val=_SECRET_VAL_ST)
@settings(max_examples=50)
def test_property_env_example_never_reproduces_input_value(
    var_name: str,
    secret_val: str,
) -> None:
    """Property: no input value ever appears in generated .env.example output."""
    decls = (
        VariableDeclaration(
            name=var_name,
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value(secret_val),
        ),
    )
    gen = generate_env_example((), decls)
    assert secret_val not in gen.rendered_text


@given(var_name=_VAR_NAME_ST, secret_val=_SECRET_VAL_ST)
@settings(max_examples=50)
def test_property_env_docs_and_schema_never_reproduce_input_value(
    var_name: str,
    secret_val: str,
) -> None:
    """Property: no input value ever appears in generated ENV.md or schema output."""
    decls = (
        VariableDeclaration(
            name=var_name,
            source_kind="dotenv",
            file_path=".env",
            line_number=1,
            meta=classify_value(secret_val),
        ),
    )
    doc = generate_env_docs((), decls)
    schema = generate_env_schema((), decls)
    assert secret_val not in doc.rendered_text
    assert secret_val not in schema.rendered_text
