"""Canary tests for Phase 2 value-blind and privacy components."""

from __future__ import annotations

from pathlib import Path

from ambit.logger import AmbitLogger
from ambit.privacy import output_guard, sanitise_exception
from ambit.valueblind import Redacted, tokenize_dotenv
from canary import assert_no_canary_in_text, create_canary_project


def test_phase2_canary_never_leaks_across_tokenizer_logger_or_errors(tmp_path: Path) -> None:
    """Verify planted canary secrets never appear in Phase 2 outputs or errors."""
    project = create_canary_project(tmp_path, suffix="phase2_9f3a")
    env_text = (project.root / ".env").read_text(encoding="utf-8")

    output_guard.clear()
    try:
        entries = tokenize_dotenv(env_text, on_raw_value=output_guard.register_seen)
        assert_no_canary_in_text(repr(entries), project.canaries)

        logger = AmbitLogger(debug=True)
        log_line = logger.log_event(
            "TOKENIZED",
            counts={"keys": len(entries)},
            debug_path="fake/.env",
        )
        assert_no_canary_in_text(log_line, project.canaries)

        for canary in project.canaries:
            output_guard.register_seen(canary)
            assert_no_canary_in_text(str(Redacted(canary)), project.canaries)
            assert_no_canary_in_text(repr(Redacted(canary)), project.canaries)

            forced_exc = RuntimeError(f"boom with {canary}")
            assert_no_canary_in_text(sanitise_exception(forced_exc), project.canaries)
    finally:
        output_guard.clear()
