"""Safe YAML and bounded text reading utilities for declaration sources."""

from __future__ import annotations

from typing import Any

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.limits import check_file_readable


def read_bounded_text(scanned_file: ScannedFile, config: AmbitConfig) -> str | None:
    """Read UTF-8 text only if the file passes size and binary checks."""
    ok, _reason = check_file_readable(scanned_file.path, max_bytes=config.max_file_bytes)
    if not ok:
        return None
    try:
        return scanned_file.path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None


def load_safe_yaml_documents(text: str) -> list[Any]:
    """Parse one or more YAML documents using ``ruamel.yaml`` in safe mode."""
    yaml = YAML(typ="safe", pure=True)
    try:
        docs = list(yaml.load_all(text))
    except YAMLError:
        return []
    return [doc for doc in docs if doc is not None]
