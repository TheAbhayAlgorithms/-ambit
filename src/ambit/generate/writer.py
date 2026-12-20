"""Safe output writer for generated files (dry-run default, never overwrite)."""

from __future__ import annotations

from pathlib import Path

from ambit.generate.models import GeneratedFile
from ambit.privacy import (
    OWNER_ONLY_FILE_MODE,
    output_guard,
    validate_safe_output_path,
)


def write_generated_file(
    generated: GeneratedFile,
    output_path: Path | None = None,
    *,
    to_stdout: bool = False,
) -> bool:
    """Write ``generated`` safely, defaulting to dry-run when ``output_path`` is None.

    Returns True if a new file was written on disk, False for dry-run or stdout.
    """
    output_guard.check_text(generated.rendered_text)

    if to_stdout:
        output_guard.emit_stdout(generated.rendered_text)
        return False

    if output_path is None:
        preview = (
            f"[dry-run] Would write {generated.variable_count} variables "
            f"(target hint: {generated.target_hint}). Pass --output PATH to write.\n"
            f"{generated.rendered_text}"
        )
        output_guard.emit_stdout(preview)
        return False

    validate_safe_output_path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_guard.write_file(output_path, generated.rendered_text, mode=OWNER_ONLY_FILE_MODE)
    return True
