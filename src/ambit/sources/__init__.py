"""Declaration source parsers for environment variable auditing."""

from __future__ import annotations

from ambit.sources.circleci import CircleCISource
from ambit.sources.compose import ComposeSource, extract_compose_env_files
from ambit.sources.dockerfile import DockerfileSource
from ambit.sources.docs_table import DocsTableSource
from ambit.sources.dotenv import DotenvSource, classify_dotenv_source_kind
from ambit.sources.github_actions import GitHubActionsSource
from ambit.sources.gitlab_ci import GitLabCISource
from ambit.sources.kubernetes import KubernetesSource
from ambit.sources.makefile import MakefileSource
from ambit.sources.package_json import PackageJsonSource
from ambit.sources.register import register_default_sources
from ambit.sources.terraform import TerraformSource

__all__ = [
    "CircleCISource",
    "ComposeSource",
    "DockerfileSource",
    "DocsTableSource",
    "DotenvSource",
    "GitHubActionsSource",
    "GitLabCISource",
    "KubernetesSource",
    "MakefileSource",
    "PackageJsonSource",
    "TerraformSource",
    "classify_dotenv_source_kind",
    "extract_compose_env_files",
    "register_default_sources",
]
