"""Typer application entry point and core CLI commands for Ambit."""

from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Optional

import typer

from ambit import __version__
from ambit.analysis import diff_env_keys, filter_by_confidence, get_rule_spec
from ambit.analysis.exit_codes import evaluate_exit_code
from ambit.cli.doctor import format_doctor_report, run_doctor_checks
from ambit.core import AmbitConfig, ScanReport
from ambit.core.baseline import (
    build_baseline,
    filter_baselined_findings,
    load_baseline,
    save_baseline,
)
from ambit.core.config import resolve_project_config
from ambit.generate import (
    generate_env_docs,
    generate_env_example,
    generate_env_schema,
    write_generated_file,
)
from ambit.logger import AmbitLogger
from ambit.privacy import (
    install_netguard,
    output_guard,
    sanitise_exception,
    uninstall_netguard,
    write_owner_only_new,
)
from ambit.registry_factory import build_default_pipeline
from ambit.reporters import emit_report

app = typer.Typer(
    name="ambit",
    help="Value-blind environment variable auditor for the terminal.",
    no_args_is_help=True,
)


@dataclass
class _CliState:
    quiet: bool = False
    verbose: bool = False
    debug: bool = False
    config_path: Optional[Path] = None


_STATE = _CliState()


@app.callback()
def _root(
    quiet: Annotated[
        bool, typer.Option("--quiet", "-q", help="Suppress non-essential output.")
    ] = False,
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Emit verbose event counts.")
    ] = False,
    debug: Annotated[bool, typer.Option("--debug", help="Include file paths in logs.")] = False,
    config: Annotated[
        Optional[Path],
        typer.Option("--config", "-c", help="Path to an explicit .ambit.json config file."),
    ] = None,
) -> None:
    """Ambit CLI root callback."""
    _STATE.quiet = quiet
    _STATE.verbose = verbose
    _STATE.debug = debug
    _STATE.config_path = config


@app.command()
def version() -> None:
    """Print the installed Ambit version."""
    output_guard.emit_stdout(f"ambit {__version__}\n")


@app.command()
def scan(
    path: Annotated[
        Path, typer.Argument(help="Project root directory to scan.")
    ] = Path("."),
    fmt: Annotated[
        str, typer.Option("--format", "-f", help="Report format: terminal, json, markdown, sarif.")
    ] = "terminal",
    output: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Write report to a new 0600 file."),
    ] = None,
    hide_low_confidence: Annotated[
        bool, typer.Option("--hide-low-confidence", help="Hide low-confidence findings.")
    ] = False,
) -> None:
    """Scan a project and report environment variable gaps and exposures."""
    cfg = resolve_project_config(path, _STATE.config_path)
    if hide_low_confidence:
        cfg = cfg.model_copy(update={"include_low_confidence": False})
    result = build_default_pipeline().run(path, config=cfg)
    filtered = filter_by_confidence(result.report.findings, cfg)
    report = ScanReport(
        root_name=result.report.root_name,
        scanned_files=result.report.scanned_files,
        skipped_files=result.report.skipped_files,
        findings=filtered,
    )
    if _STATE.verbose and not _STATE.quiet:
        log = AmbitLogger(debug=_STATE.debug)
        log.log_event(
            "SCAN_OK",
            counts={"files": report.scanned_files, "findings": len(report.findings)},
        )
    if not _STATE.quiet or output is not None:
        emit_report(report, fmt=fmt, output_path=output)


@app.command()
def check(
    path: Annotated[
        Path, typer.Argument(help="Project root directory to check.")
    ] = Path("."),
    fail_on: Annotated[
        str, typer.Option("--fail-on", help="Severity threshold: info, warning, error, critical.")
    ] = "error",
    fmt: Annotated[
        str, typer.Option("--format", "-f", help="Report format: terminal, json, markdown, sarif.")
    ] = "terminal",
    baseline_path: Annotated[
        Optional[Path],
        typer.Option("--baseline", help="Path to a baseline file of accepted findings."),
    ] = None,
    output: Annotated[
        Optional[Path],
        typer.Option("--output", "-o", help="Write report to a new 0600 file."),
    ] = None,
    hide_low_confidence: Annotated[
        bool, typer.Option("--hide-low-confidence", help="Hide low-confidence findings.")
    ] = False,
) -> None:
    """Run CI check with exit codes, --fail-on threshold, and optional baseline."""
    cfg = resolve_project_config(path, _STATE.config_path)
    if hide_low_confidence:
        cfg = cfg.model_copy(update={"include_low_confidence": False})
    result = build_default_pipeline().run(path, config=cfg)
    findings = filter_by_confidence(result.report.findings, cfg)
    if baseline_path is not None:
        baseline_obj = load_baseline(baseline_path)
        findings = filter_baselined_findings(findings, baseline_obj)
    filtered_report = ScanReport(
        root_name=result.report.root_name,
        scanned_files=result.report.scanned_files,
        skipped_files=result.report.skipped_files,
        findings=findings,
    )
    if not _STATE.quiet or output is not None:
        emit_report(filtered_report, fmt=fmt, output_path=output)
    code = evaluate_exit_code(findings, fail_on=fail_on)
    if code != 0:
        raise typer.Exit(code=code)


@app.command()
def baseline(
    path: Annotated[
        Path, typer.Argument(help="Project root directory to scan.")
    ] = Path("."),
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="New baseline file path to write."),
    ] = Path(".ambit-baseline.json"),
) -> None:
    """Save current findings as a baseline file (fingerprints only)."""
    result = build_default_pipeline().run(path)
    base = build_baseline(result.report.findings)
    save_baseline(base, output)
    output_guard.emit_stdout(
        f"Saved baseline with {len(base.fingerprints)} fingerprints to {output}.\n"
    )


@app.command()
def diff(
    file_a: Annotated[Path, typer.Argument(help="First dotenv file to compare.")],
    file_b: Annotated[Path, typer.Argument(help="Second dotenv file to compare.")],
) -> None:
    """Compare two dotenv files by variable key names only."""
    res = diff_env_keys(file_a, file_b)
    lines = [
        f"Only in {file_a.name}: {', '.join(res.only_in_a) or '(none)'}",
        f"Only in {file_b.name}: {', '.join(res.only_in_b) or '(none)'}",
        f"In both: {len(res.in_both)} keys",
    ]
    output_guard.emit_stdout("\n".join(lines) + "\n")


@app.command()
def explain(
    rule_id: Annotated[str, typer.Argument(help="Rule identifier such as R001 or R008.")],
) -> None:
    """Explain an audit rule and how to remediate it."""
    spec = get_rule_spec(rule_id)
    if spec is None:
        output_guard.emit_stderr(f"Unknown rule ID: {rule_id}\n")
        raise typer.Exit(code=1)
    text = (
        f"{spec.rule_id} - {spec.title} (default severity: {spec.default_severity.value})\n"
        f"Summary: {spec.summary}\n"
        f"Fix: {spec.remediation}\n"
    )
    output_guard.emit_stdout(text)


@app.command()
def init(
    path: Annotated[
        Path, typer.Argument(help="Directory where .ambit.json should be created.")
    ] = Path("."),
) -> None:
    """Create a default .ambit.json configuration file (never overwrites)."""
    target = path / ".ambit.json"
    default_cfg = AmbitConfig().model_dump_json(indent=2) + "\n"
    write_owner_only_new(target, default_cfg)
    output_guard.emit_stdout(f"Created {target}\n")


@app.command()
def completion(
    shell: Annotated[str, typer.Argument(help="Target shell: bash, zsh, or fish.")] = "zsh",
) -> None:
    """Print shell completion instructions for Ambit."""
    normalized = shell.strip().lower()
    if normalized not in {"bash", "zsh", "fish"}:
        output_guard.emit_stderr(f"Unsupported shell: {shell}\n")
        raise typer.Exit(code=1)
    scripts = {
        "bash": 'eval "$(_AMBIT_COMPLETE=bash_source ambit)"\n',
        "zsh": 'eval "$(_AMBIT_COMPLETE=zsh_source ambit)"\n',
        "fish": "_AMBIT_COMPLETE=fish_source ambit | source\n",
    }
    output_guard.emit_stdout(scripts[normalized])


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
    cfg = resolve_project_config(path, _STATE.config_path)
    result = build_default_pipeline().run(path, config=cfg)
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
    cfg = resolve_project_config(path, _STATE.config_path)
    result = build_default_pipeline().run(path, config=cfg)
    generated = generate_env_docs(result.uses, result.declarations)
    write_generated_file(generated, output_path=output, to_stdout=stdout)


def main() -> None:
    """Run the Ambit CLI application with netguard and sanitised error handling."""
    install_netguard()
    try:
        app()
    except typer.Exit:
        raise
    except Exception as exc:
        safe = sanitise_exception(exc, debug=_STATE.debug)
        output_guard.emit_stderr(f"Error: {safe}\n")
        raise typer.Exit(code=1) from None
    finally:
        uninstall_netguard()
        output_guard.clear()
