"""Typer application entry point and core CLI commands for Ambit."""

from __future__ import annotations

import typer

from ambit import __version__
from ambit.cli.doctor import format_doctor_report, run_doctor_checks
from ambit.privacy import output_guard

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


def main() -> None:
    """Run the Ambit CLI application."""
    app()
