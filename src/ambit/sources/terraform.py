"""Terraform variable and TF_VAR_ declaration source (safe HCL2 parsing)."""

from __future__ import annotations

from typing import Any

import hcl2

from ambit.core.config import AmbitConfig
from ambit.core.file_model import ScannedFile
from ambit.core.findings import VariableDeclaration
from ambit.privacy import output_guard
from ambit.sources.yaml_utils import read_bounded_text
from ambit.valueblind import classify_value


def _find_line(lines: list[str], name: str) -> int:
    for idx, line in enumerate(lines, start=1):
        if name in line:
            return idx
    return 1


def _tf_var_name(name: str) -> str:
    return name if name.startswith("TF_VAR_") else f"TF_VAR_{name}"


class TerraformSource:
    """Extracts Terraform ``variable`` blocks as ``TF_VAR_*`` declarations."""

    def extract(
        self,
        scanned_file: ScannedFile,
        config: AmbitConfig,
    ) -> tuple[VariableDeclaration, ...]:
        """Parse HCL2 safely and return key-only declarations."""
        text = read_bounded_text(scanned_file, config)
        if text is None:
            return ()
        try:
            parsed: dict[str, Any] = hcl2.loads(text)  # type: ignore[attr-defined]
        except Exception:
            return ()

        lines = text.splitlines()
        decls: list[VariableDeclaration] = []

        if scanned_file.path.suffix.lower() == ".tfvars":
            for raw_name, raw_val in parsed.items():
                name = str(raw_name)
                val_str = "" if raw_val is None else str(raw_val)
                if val_str:
                    output_guard.register_seen(val_str)
                decls.append(
                    VariableDeclaration(
                        name=_tf_var_name(name),
                        source_kind="terraform_tfvars",
                        file_path=scanned_file.relative_path,
                        line_number=_find_line(lines, name),
                        meta=classify_value(val_str),
                    )
                )
            return tuple(decls)

        variables = parsed.get("variable")
        if isinstance(variables, list):
            for block in variables:
                if not isinstance(block, dict):
                    continue
                for raw_name, body in block.items():
                    name = str(raw_name)
                    default_str = ""
                    if isinstance(body, dict) and "default" in body and body["default"] is not None:
                        default_str = str(body["default"])
                        if default_str:
                            output_guard.register_seen(default_str)
                    decls.append(
                        VariableDeclaration(
                            name=_tf_var_name(name),
                            source_kind="terraform",
                            file_path=scanned_file.relative_path,
                            line_number=_find_line(lines, name),
                            meta=classify_value(default_str),
                        )
                    )
        return tuple(decls)
