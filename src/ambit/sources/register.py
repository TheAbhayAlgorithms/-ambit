"""Default registration of all built-in declaration sources."""

from __future__ import annotations

from ambit.core.file_model import FileKind
from ambit.core.registry import PluginRegistry
from ambit.sources.circleci import CircleCISource
from ambit.sources.compose import ComposeSource
from ambit.sources.dockerfile import DockerfileSource
from ambit.sources.docs_table import DocsTableSource
from ambit.sources.dotenv import DotenvSource
from ambit.sources.github_actions import GitHubActionsSource
from ambit.sources.gitlab_ci import GitLabCISource
from ambit.sources.kubernetes import KubernetesSource
from ambit.sources.makefile import MakefileSource
from ambit.sources.package_json import PackageJsonSource
from ambit.sources.terraform import TerraformSource


def register_default_sources(registry: PluginRegistry) -> PluginRegistry:
    """Register all built-in declaration sources on ``registry``."""
    registry.register_source(FileKind.DOTENV, DotenvSource())
    registry.register_source(FileKind.COMPOSE, ComposeSource())
    registry.register_source(FileKind.DOCKERFILE, DockerfileSource())
    registry.register_source(FileKind.KUBERNETES, KubernetesSource())
    registry.register_source(FileKind.CI, GitHubActionsSource())
    registry.register_source(FileKind.CI, GitLabCISource())
    registry.register_source(FileKind.CI, CircleCISource())
    registry.register_source(FileKind.TERRAFORM, TerraformSource())
    registry.register_source(FileKind.MAKEFILE, MakefileSource())
    registry.register_source(FileKind.PACKAGE_JSON, PackageJsonSource())
    registry.register_source(FileKind.DOCS, DocsTableSource())
    return registry
