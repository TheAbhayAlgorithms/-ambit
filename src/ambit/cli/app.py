"""Typer application entry point and core CLI commands for Ambit."""

from pathlib import Path
from typing import Annotated, Optional

import typer

from ambit import __version__
from ambit.cli.doctor import format_doctor_report, run_doctor_checks
from ambit.generate import (
    generate_env_docs,
    generate_env_example,
    generate_env_schema,
    write_generated_file,
)
from ambit.privacy import output_guard
from ambit.registry_factory import build_default_pipeline

app = typer.Typer(
    name="ambit",
    help="Value-blind environment variable auditor for the terminal.",
    no_args_is_help=True,
)


@app.callback()
def _root() -> None:
    """Ambit CLI root callback."""


@app.command()
def version() -> None:
    """Print the installed Ambit version."""
    output_guard.emit_stdout(f"ambit {__version__}\n")


@app.command()
def doctor() -> None:
    """Verify privacy guards, permissions, and privilege checks."""
    checks = run_doctor_checks()
    output_guard.emit_stdout(format_doctor_report(checks))
    if not all(check.passed for check in checks):
        raise typer.Exit(code=1)


@app.command()
def generate(
    path: Annotated[
        Path, typer.Argument(help="Project root directory to scan.")
    ] = Path("."),
    output: Annotated[
        Optional[Path],
        typer.Option(
            "--output",
            "-o",
            help="New file path to write (dry-run by default if omitted).",
        ),
    ] = None,
    stdout: Annotated[
        bool, typer.Option("--stdout", help="Print generated output to stdout.")
    ] = False,
    schema: Annotated[
        bool, typer.Option("--schema", help="Generate JSON Schema instead of .env.example.")
    ] = False,
) -> None:
    """Generate a placeholder-only .env.example or JSON Schema (dry-run by default)."""
    result = build_default_pipeline().run(path)
    generated = (
        generate_env_schema(result.uses, result.declarations)
        if schema
        else generate_env_example(result.uses, result.declarations)
    )
    write_generated_file(generated, output_path=output, to_stdout=stdout)


@app.command()
def docs(
    path: Annotated[
        Path, typer.Argument(help="Project root directory to scan.")
    ] = Path("."),
    output: Annotated[
        Optional[Path],
        typer.Option(
            "--output",
            "-o",
            help="New file path to write ENV.md (dry-run by default if omitted).",
        ),
    ] = None,
    stdout: Annotated[
        bool, typer.Option("--stdout", help="Print ENV.md to stdout.")
    ] = False,
) -> None:
    """Generate ENV.md documentation (dry-run by default)."""
    result = build_default_pipeline().run(path)
    generated = generate_env_docs(result.uses, result.declarations)
    write_generated_file(generated, output_path=output, to_stdout=stdout)


def main() -> None:
    """Run the Ambit CLI application."""
    app()
