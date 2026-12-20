"""Pinned tree-sitter grammar loader with zero runtime downloads."""

from __future__ import annotations

import importlib
from functools import lru_cache

from tree_sitter import Language, Parser

_GRAMMAR_SPECS: dict[str, tuple[str, str]] = {
    "python": ("tree_sitter_python", "language"),
    "javascript": ("tree_sitter_javascript", "language"),
    "typescript": ("tree_sitter_typescript", "language_typescript"),
    "tsx": ("tree_sitter_typescript", "language_tsx"),
    "go": ("tree_sitter_go", "language"),
    "ruby": ("tree_sitter_ruby", "language"),
    "java": ("tree_sitter_java", "language"),
    "kotlin": ("tree_sitter_kotlin", "language"),
    "php": ("tree_sitter_php", "language_php"),
    "rust": ("tree_sitter_rust", "language"),
    "csharp": ("tree_sitter_c_sharp", "language"),
    "shell": ("tree_sitter_bash", "language"),
}


@lru_cache(maxsize=16)
def load_language(name: str) -> Language | None:
    """Load a pre-installed tree-sitter ``Language`` or return ``None`` if missing."""
    spec = _GRAMMAR_SPECS.get(name)
    if spec is None:
        return None
    module_name, attr_name = spec
    try:
        mod = importlib.import_module(module_name)
        factory = getattr(mod, attr_name)
        return Language(factory())
    except (ImportError, AttributeError):
        return None


def create_parser(language_name: str) -> Parser | None:
    """Create a tree-sitter ``Parser`` for ``language_name``, or ``None``."""
    lang = load_language(language_name)
    if lang is None:
        return None
    return Parser(lang)


def available_grammars() -> dict[str, bool]:
    """Return availability status for every pinned grammar."""
    return {name: load_language(name) is not None for name in _GRAMMAR_SPECS}
