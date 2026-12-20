"""Key-only environment file diff helper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ambit.privacy import output_guard
from ambit.valueblind import tokenize_dotenv


@dataclass(frozen=True)
class EnvKeyDiff:
    """Key-only comparison between two dotenv files (never stores values)."""

    only_in_a: tuple[str, ...]
    only_in_b: tuple[str, ...]
    in_both: tuple[str, ...]


def diff_env_keys(file_a: Path, file_b: Path) -> EnvKeyDiff:
    """Compare two dotenv files by variable key names only."""
    text_a = file_a.read_text(encoding="utf-8", errors="ignore")
    text_b = file_b.read_text(encoding="utf-8", errors="ignore")

    keys_a = {e.key for e in tokenize_dotenv(text_a, on_raw_value=output_guard.register_seen)}
    keys_b = {e.key for e in tokenize_dotenv(text_b, on_raw_value=output_guard.register_seen)}

    return EnvKeyDiff(
        only_in_a=tuple(sorted(keys_a - keys_b)),
        only_in_b=tuple(sorted(keys_b - keys_a)),
        in_both=tuple(sorted(keys_a & keys_b)),
    )
