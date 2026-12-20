"""Plugin registry for language detectors and declaration sources."""

from __future__ import annotations

from typing import Protocol

from ambit.core.config import AmbitConfig
from ambit.core.file_model import FileKind, ScannedFile
from ambit.core.findings import VariableDeclaration, VariableUse


class LanguageDetector(Protocol):
    """Protocol for a per-language environment variable usage detector."""

    def detect(self, scanned_file: ScannedFile, config: AmbitConfig) -> tuple[VariableUse, ...]:
        """Return detected variable uses in ``scanned_file``."""


class DeclarationSource(Protocol):
    """Protocol for a configuration or dotenv declaration source parser."""

    def extract(
        self, scanned_file: ScannedFile, config: AmbitConfig
    ) -> tuple[VariableDeclaration, ...]:
        """Return declared variable keys in ``scanned_file``."""


class PluginRegistry:
    """Registry mapping languages and file kinds to detector/source plugins."""

    def __init__(self) -> None:
        self._detectors: dict[str, LanguageDetector] = {}
        self._sources: dict[FileKind, list[DeclarationSource]] = {}

    def register_detector(self, language: str, detector: LanguageDetector) -> None:
        """Register a detector for ``language``."""
        self._detectors[language] = detector

    def get_detector(self, language: str) -> LanguageDetector | None:
        """Return the detector registered for ``language``, if any."""
        return self._detectors.get(language)

    def register_source(self, kind: FileKind, source: DeclarationSource) -> None:
        """Register a declaration source parser for ``kind``."""
        self._sources.setdefault(kind, []).append(source)

    def get_sources(self, kind: FileKind) -> tuple[DeclarationSource, ...]:
        """Return all declaration source parsers registered for ``kind``."""
        return tuple(self._sources.get(kind, ()))

    def registered_languages(self) -> tuple[str, ...]:
        """Return sorted names of all registered detector languages."""
        return tuple(sorted(self._detectors))
