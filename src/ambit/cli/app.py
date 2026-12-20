"""Typer application entry point and core CLI commands for Ambit."""

from __future__ import annotations

import typer

from ambit import __version__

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
    typer.echo(f"ambit {__version__}")


def main() -> None:
    """Run the Ambit CLI application."""
    app()
