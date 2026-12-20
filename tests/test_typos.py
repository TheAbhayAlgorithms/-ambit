"""Unit tests for R007 near-miss typo detection."""

from __future__ import annotations

from ambit.analysis.typos import check_r007_near_miss_typos
from ambit.core import VariableDeclaration, VariableUse


def test_r007_detects_case_and_edit_distance_typos() -> None:
    """Verify R007 catches DB_HOSt -> DB_HOST and DATABSE_URL -> DATABASE_URL."""
    decls = (
        VariableDeclaration(name="DB_HOST", source_kind="dotenv", file_path=".env", line_number=1),
        VariableDeclaration(
            name="DATABASE_URL", source_kind="dotenv", file_path=".env", line_number=2
        ),
    )
    uses = (
        VariableUse(
            name="DB_HOSt", file_path="cfg.js", line_number=10, access_style="process.env.X"
        ),
        VariableUse(
            name="DATABSE_URL", file_path="db.py", line_number=3, access_style="os.getenv"
        ),
        VariableUse(
            name="COMPLETELY_UNRELATED",
            file_path="app.py",
            line_number=8,
            access_style="os.getenv",
        ),
    )
    findings = check_r007_near_miss_typos(uses, decls)
    assert [f.variable_name for f in findings] == ["DB_HOSt", "DATABSE_URL"]
    assert "DB_HOST" in findings[0].suggestion
    assert "DATABASE_URL" in findings[1].suggestion
