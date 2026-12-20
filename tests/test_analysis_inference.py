"""Unit tests for framework awareness and required/optional inference."""

from __future__ import annotations

from ambit.analysis.frameworks import is_client_exposed_name, is_runtime_builtin
from ambit.analysis.requirement import is_variable_required
from ambit.core import VariableUse


def test_framework_prefix_and_builtin_helpers() -> None:
    """Verify client-exposed prefixes and standard runtime builtins."""
    assert is_client_exposed_name("NEXT_PUBLIC_API_URL") is True
    assert is_client_exposed_name("VITE_KEY") is True
    assert is_client_exposed_name("DATABASE_URL") is False
    assert is_runtime_builtin("NODE_ENV") is True
    assert is_runtime_builtin("STRIPE_KEY") is False


def test_is_variable_required_infers_from_has_default() -> None:
    """Verify a variable is required if any concrete read lacks a default."""
    optional_only = [
        VariableUse(
            name="PORT",
            file_path="a.py",
            line_number=1,
            access_style="os.getenv",
            has_default=True,
        )
    ]
    mixed = [
        *optional_only,
        VariableUse(
            name="PORT",
            file_path="b.py",
            line_number=4,
            access_style="os.environ[]",
            has_default=False,
        ),
    ]
    assert is_variable_required(optional_only) is False
    assert is_variable_required(mixed) is True
