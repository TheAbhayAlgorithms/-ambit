"""File classification and value-blind scanned file model."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, ConfigDict


class FileKind(str, Enum):
    """High-level role of a scanned file in environment variable auditing."""

    SOURCE = "source"
    DOTENV = "dotenv"
    COMPOSE = "compose"
    DOCKERFILE = "dockerfile"
    KUBERNETES = "kubernetes"
    CI = "ci"
    TERRAFORM = "terraform"
    MAKEFILE = "makefile"
    PACKAGE_JSON = "package_json"
    DOCS = "docs"
    OTHER = "other"


_LANGUAGE_BY_SUFFIX: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".go": "go",
    ".rb": "ruby",
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".php": "php",
    ".rs": "rust",
    ".cs": "csharp",
    ".sh": "shell",
    ".bash": "shell",
    ".zsh": "shell",
}


def classify_language(path: Path) -> str | None:
    """Return the detector language identifier for ``path``, if supported."""
    return _LANGUAGE_BY_SUFFIX.get(path.suffix.lower())


def classify_file_kind(relative_path: Path) -> FileKind:
    """Classify a project-relative path into a ``FileKind``."""
    name = relative_path.name
    lower_name = name.lower()
    posix = relative_path.as_posix().lower()

    if name == ".env" or name.startswith(".env."):
        return FileKind.DOTENV
    if lower_name in {"dockerfile"} or lower_name.startswith("dockerfile."):
        return FileKind.DOCKERFILE
    if lower_name in {
        "docker-compose.yml",
        "docker-compose.yaml",
        "compose.yml",
        "compose.yaml",
    }:
        return FileKind.COMPOSE
    if (
        ".github/workflows/" in posix
        or lower_name == ".gitlab-ci.yml"
        or (".circleci/" in posix and lower_name == "config.yml")
    ):
        return FileKind.CI
    if relative_path.suffix.lower() in {".yml", ".yaml"} and (
        any(seg in posix for seg in ("k8s/", "kubernetes/", "manifests/", "deploy/"))
        or any(
            tok in lower_name
            for tok in ("k8s", "deployment", "secret", "configmap", "statefulset")
        )
    ):
        return FileKind.KUBERNETES
    if relative_path.suffix.lower() in {".tf", ".tfvars"}:
        return FileKind.TERRAFORM
    if lower_name in {"makefile", "gnumakefile"}:
        return FileKind.MAKEFILE
    if lower_name == "package.json":
        return FileKind.PACKAGE_JSON
    if relative_path.suffix.lower() in {".md", ".rst"}:
        return FileKind.DOCS
    if classify_language(relative_path) is not None:
        return FileKind.SOURCE
    return FileKind.OTHER


class ScannedFile(BaseModel):
    """Metadata for a single file discovered by the scanner (no file content)."""

    model_config = ConfigDict(frozen=True)

    path: Path
    relative_path: str
    kind: FileKind
    language: Optional[str] = None
    size_bytes: int = 0
