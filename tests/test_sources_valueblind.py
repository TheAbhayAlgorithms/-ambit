"""Tests verifying no raw value leaves any declaration source parser."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources import ComposeSource, DotenvSource, KubernetesSource


def test_seen_values_registered_in_outputguard_and_never_in_decls(tmp_path: Path) -> None:
    """Verify parsers register seen values in output_guard and drop them."""
    secret = "CANARY_TRIPWIRE_9f3a"
    env_f = tmp_path / ".env"
    env_f.write_text(f"KEY1={secret}\n", encoding="utf-8")
    comp_f = tmp_path / "docker-compose.yml"
    comp_f.write_text(
        f"services:\n  a:\n    environment:\n      KEY2: {secret}\n",
        encoding="utf-8",
    )
    k8s_f = tmp_path / "k8s.yaml"
    k8s_f.write_text(f"kind: Secret\nstringData:\n  KEY3: {secret}\n", encoding="utf-8")

    output_guard.clear()
    try:
        d1 = DotenvSource().extract(
            ScannedFile(path=env_f, relative_path=".env", kind=FileKind.DOTENV),
            AmbitConfig(),
        )
        d2 = ComposeSource().extract(
            ScannedFile(path=comp_f, relative_path="docker-compose.yml", kind=FileKind.COMPOSE),
            AmbitConfig(),
        )
        d3 = KubernetesSource().extract(
            ScannedFile(path=k8s_f, relative_path="k8s.yaml", kind=FileKind.KUBERNETES),
            AmbitConfig(),
        )
        assert output_guard.seen_count() >= 1
        for decl in (*d1, *d2, *d3):
            assert secret not in decl.model_dump_json()
    finally:
        output_guard.clear()
