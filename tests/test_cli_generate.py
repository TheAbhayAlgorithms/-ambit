"""Unit tests for the ``ambit generate`` and ``ambit docs`` CLI commands."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from ambit.cli.app import app

runner = CliRunner()


def test_cli_generate_dry_run_and_write_new_file(tmp_path: Path) -> None:
    """Verify `ambit generate` defaults to dry-run and writes with --output."""
    project = tmp_path / "fake_proj"
    project.mkdir()
    (project / "app.py").write_text('import os\nDB = os.getenv("DATABASE_URL")\n', encoding="utf-8")

    dry = runner.invoke(app, ["generate", str(project)])
    assert dry.exit_code == 0
    assert "[dry-run]" in dry.stdout
    assert "DATABASE_URL=postgresql://" in dry.stdout

    out_file = tmp_path / "out.env.example"
    written = runner.invoke(app, ["generate", str(project), "--output", str(out_file)])
    assert written.exit_code == 0
    assert out_file.exists()
    assert "DATABASE_URL=" in out_file.read_text(encoding="utf-8")


def test_cli_docs_stdout_and_write_new_file(tmp_path: Path) -> None:
    """Verify `ambit docs` prints Markdown with --stdout and writes with --output."""
    project = tmp_path / "fake_docs_proj"
    project.mkdir()
    (project / "app.py").write_text(
        'import os\nPORT = os.getenv("PORT", "8080")\n',
        encoding="utf-8",
    )

    res_stdout = runner.invoke(app, ["docs", str(project), "--stdout"])
    assert res_stdout.exit_code == 0
    assert "| `PORT` |" in res_stdout.stdout

    out_md = tmp_path / "ENV.md"
    res_write = runner.invoke(app, ["docs", str(project), "--output", str(out_md)])
    assert res_write.exit_code == 0
    assert out_md.exists()
    assert "| `PORT` |" in out_md.read_text(encoding="utf-8")


def test_cli_generate_schema_stdout(tmp_path: Path) -> None:
    """Verify `ambit generate --schema --stdout` outputs valid JSON Schema."""
    project = tmp_path / "fake_schema_proj"
    project.mkdir()
    (project / "app.py").write_text(
        'import os\nDB = os.environ["DATABASE_URL"]\n',
        encoding="utf-8",
    )

    res = runner.invoke(app, ["generate", str(project), "--schema", "--stdout"])
    assert res.exit_code == 0
    assert '"DATABASE_URL"' in res.stdout
