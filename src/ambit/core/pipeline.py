"""Scan pipeline orchestrating walk, detection, extraction, and reporting."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import Finding, ScanReport, VariableDeclaration, VariableUse
from ambit.core.registry import PluginRegistry
from ambit.core.walker import WalkResult, walk_project
from ambit.privacy import refuse_elevated_rights

AnalyzerFn = Callable[
    [tuple[VariableUse, ...], tuple[VariableDeclaration, ...]],
    tuple[Finding, ...],
]
ExposureFn = Callable[
    [
        Path,
        tuple[ScannedFile, ...],
        tuple[VariableUse, ...],
        tuple[VariableDeclaration, ...],
    ],
    tuple[Finding, ...],
]


@dataclass(frozen=True)
class PipelineResult:
    """Structured result of running the scan pipeline."""

    walk: WalkResult
    uses: tuple[VariableUse, ...]
    declarations: tuple[VariableDeclaration, ...]
    report: ScanReport


class ScanPipeline:
    """Coordinates project walking, plugin execution, and report assembly."""

    def __init__(
        self,
        registry: PluginRegistry | None = None,
        analyzer: AnalyzerFn | None = None,
        exposure_checker: ExposureFn | None = None,
    ) -> None:
        self._registry = registry if registry is not None else PluginRegistry()
        self._analyzer = analyzer
        self._exposure_checker = exposure_checker

    def run(self, root: Path, config: AmbitConfig | None = None) -> PipelineResult:
        """Execute a full value-blind scan on ``root``."""
        refuse_elevated_rights()
        cfg = config if config is not None else AmbitConfig()
        walk = walk_project(root, cfg)

        uses: list[VariableUse] = []
        declarations: list[VariableDeclaration] = []

        for scanned_file in walk.files:
            if scanned_file.language is not None:
                detector = self._registry.get_detector(scanned_file.language)
                if detector is not None:
                    uses.extend(detector.detect(scanned_file, cfg))

            for source in self._registry.get_sources(scanned_file.kind):
                declarations.extend(source.extract(scanned_file, cfg))

        uses_tuple = tuple(uses)
        decls_tuple = tuple(declarations)
        findings_list: list[Finding] = []
        if self._analyzer is not None:
            findings_list.extend(self._analyzer(uses_tuple, decls_tuple))
        if self._exposure_checker is not None:
            findings_list.extend(
                self._exposure_checker(walk.root, walk.files, uses_tuple, decls_tuple)
            )
        findings = tuple(findings_list)

        report = ScanReport(
            root_name=walk.root.name,
            scanned_files=len(walk.files),
            skipped_files=walk.skipped_count,
            findings=findings,
        )
        return PipelineResult(
            walk=walk,
            uses=uses_tuple,
            declarations=decls_tuple,
            report=report,
        )
