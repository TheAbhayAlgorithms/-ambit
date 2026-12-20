"""Unit tests for secret-looking name heuristics and R008 client prefix exposure."""

from __future__ import annotations

from ambit.core import Severity, VariableDeclaration, VariableUse
from ambit.exposure.client_prefix import check_r008_client_prefix_exposure
from ambit.exposure.secrets import is_secret_looking_name


def test_r008_flags_secret_behind_client_prefix() -> None:
    """Verify R008 flags NEXT_PUBLIC_/VITE_ secret names but not benign ones."""
    assert is_secret_looking_name("STRIPE_SECRET_KEY") is True
    assert is_secret_looking_name("APP_TITLE") is False

    decls = (
        VariableDeclaration(
            name="NEXT_PUBLIC_ADMIN_SECRET",
            source_kind="dotenv",
            file_path=".env.local",
            line_number=1,
        ),
        VariableDeclaration(
            name="NEXT_PUBLIC_APP_NAME",
            source_kind="dotenv",
            file_path=".env.local",
            line_number=2,
        ),
    )
    uses = (
        VariableUse(
            name="VITE_PRIVATE_TOKEN",
            file_path="src/client.ts",
            line_number=4,
            access_style="import.meta.env.X",
        ),
    )
    findings = check_r008_client_prefix_exposure(uses, decls)
    assert {f.variable_name for f in findings} == {
        "NEXT_PUBLIC_ADMIN_SECRET",
        "VITE_PRIVATE_TOKEN",
    }
    assert all(f.severity == Severity.CRITICAL for f in findings)
