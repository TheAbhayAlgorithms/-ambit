"""Unit tests for the Kubernetes declaration source."""

from __future__ import annotations

from pathlib import Path

from ambit.core import AmbitConfig, FileKind, ScannedFile
from ambit.privacy import output_guard
from ambit.sources.kubernetes import KubernetesSource


def test_kubernetes_source_extracts_env_configmap_and_secret_keys_only(tmp_path: Path) -> None:
    """Verify KubernetesSource extracts keys only from Deployment, ConfigMap, Secret."""
    manifest = tmp_path / "k8s.yaml"
    manifest.write_text(
        "apiVersion: apps/v1\n"
        "kind: Deployment\n"
        "spec:\n"
        "  template:\n"
        "    spec:\n"
        "      containers:\n"
        "        - name: app\n"
        "          env:\n"
        "            - name: DEPLOY_PORT\n"
        '              value: "8080"\n'
        "---\n"
        "apiVersion: v1\n"
        "kind: Secret\n"
        "stringData:\n"
        "  SECRET_TOKEN: CANARY_K8S_SECRET_9f3a\n"
        "---\n"
        "apiVersion: v1\n"
        "kind: ConfigMap\n"
        "data:\n"
        "  LOG_LEVEL: info\n",
        encoding="utf-8",
    )

    output_guard.clear()
    try:
        decls = KubernetesSource().extract(
            ScannedFile(path=manifest, relative_path="k8s.yaml", kind=FileKind.KUBERNETES),
            AmbitConfig(),
        )
        assert [d.name for d in decls] == ["DEPLOY_PORT", "SECRET_TOKEN", "LOG_LEVEL"]
        assert "CANARY_K8S_SECRET_9f3a" not in repr(decls)
    finally:
        output_guard.clear()
