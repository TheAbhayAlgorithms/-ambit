"""Unit tests for the Terraform declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.terraform import TerraformSource


def test_terraform_source_extracts_variables_and_tfvars_without_values(tmp_path: Path) -> None:
    """Verify TerraformSource emits TF_VAR_ keys and drops default/tfvars values."""
    tf = tmp_path / "main.tf"
    tf.write_text(
        'variable "db_password" {\n'
        '  default = "CANARY_TF_9f3a"\n'
        "}\n"
        'variable "TF_VAR_region" {}\n',
        encoding="utf-8",
    )
    tfvars = tmp_path / "prod.tfvars"
    tfvars.write_text('api_token = "CANARY_TFVARS_9f3a"\n', encoding="utf-8")

    output_guard.clear()
    try:
        src = TerraformSource()
        tf_decls = src.extract(
            ScannedFile(path=tf, relative_path="main.tf", kind=FileKind.TERRAFORM),
            AmbitConfig(),
        )
        tfvars_decls = src.extract(
            ScannedFile(path=tfvars, relative_path="prod.tfvars", kind=FileKind.TERRAFORM),
            AmbitConfig(),
        )

        assert [d.name for d in tf_decls] == ["TF_VAR_db_password", "TF_VAR_region"]
        assert [d.name for d in tfvars_decls] == ["TF_VAR_api_token"]
        assert "CANARY_TF_9f3a" not in repr(tf_decls)
        assert "CANARY_TFVARS_9f3a" not in repr(tfvars_decls)
    finally:
        output_guard.clear()
