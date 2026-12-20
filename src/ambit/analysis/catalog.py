"""Rule metadata catalog for ``ambit explain`` and documentation."""

from __future__ import annotations

from dataclasses import dataclass

from ambit.core.findings import Severity


@dataclass(frozen=True)
class RuleSpec:
    """Metadata describing a single Ambit audit rule."""

    rule_id: str
    title: str
    default_severity: Severity
    summary: str
    remediation: str


RULE_CATALOG: dict[str, RuleSpec] = {
    "R001": RuleSpec(
        "R001",
        "Used but not declared",
        Severity.ERROR,
        "A variable is read in source code but not declared in .env or config.",
        "Declare the variable in .env and .env.example.",
    ),
    "R002": RuleSpec(
        "R002",
        "Declared but unused",
        Severity.WARNING,
        "A variable is declared in .env or config but never referenced in code.",
        "Remove the unused variable or wire it into application code.",
    ),
    "R003": RuleSpec(
        "R003",
        "Undocumented variable",
        Severity.INFO,
        "A variable is declared in .env but missing from .env.example or docs.",
        "Add a placeholder entry to .env.example and document it.",
    ),
    "R004": RuleSpec(
        "R004",
        "Missing from .env",
        Severity.WARNING,
        "A variable is listed in .env.example but missing from .env.",
        "Add the variable to your local .env file if required.",
    ),
    "R005": RuleSpec(
        "R005",
        "Duplicate key",
        Severity.WARNING,
        "The same variable key is declared more than once in a single file.",
        "Remove duplicate entries so only one definition remains.",
    ),
    "R006": RuleSpec(
        "R006",
        "Naming convention",
        Severity.INFO,
        "A variable name does not follow UPPER_SNAKE_CASE.",
        "Rename the variable to UPPER_SNAKE_CASE.",
    ),
    "R007": RuleSpec(
        "R007",
        "Near-miss typo",
        Severity.WARNING,
        "An undeclared variable use closely resembles a declared variable name.",
        "Check for typos and align with the declared variable name.",
    ),
    "R008": RuleSpec(
        "R008",
        "Client-exposed secret prefix",
        Severity.CRITICAL,
        "A secret-looking variable uses a client-bundled prefix such as NEXT_PUBLIC_.",
        "Move the secret to a server-only variable without a client prefix.",
    ),
    "R009": RuleSpec(
        "R009",
        "Env file tracked by git",
        Severity.CRITICAL,
        "A real .env file is tracked in the git index.",
        "Untrack the file with git rm --cached and rotate any exposed credentials.",
    ),
    "R010": RuleSpec(
        "R010",
        "Env file not gitignored",
        Severity.ERROR,
        "A real .env file is not covered by .gitignore.",
        "Add .env and .env.* (excluding .env.example) to .gitignore.",
    ),
    "R011": RuleSpec(
        "R011",
        "Real-looking value in example file",
        Severity.ERROR,
        "An example file contains a value whose shape looks like a real secret.",
        "Replace it with a clear placeholder such as your_api_key_here.",
    ),
    "R012": RuleSpec(
        "R012",
        "Hard-coded secret-looking default",
        Severity.ERROR,
        "Source code supplies a literal default on a secret-looking variable.",
        "Remove the hard-coded default and require the variable from the environment.",
    ),
    "R013": RuleSpec(
        "R013",
        "Environment dump",
        Severity.WARNING,
        "Source code serializes or dumps the entire environment mapping.",
        "Read only specific required keys instead of dumping the full environment.",
    ),
    "R014": RuleSpec(
        "R014",
        "Empty required value",
        Severity.ERROR,
        "A required variable is declared in .env with an empty value.",
        "Provide a non-empty value for the required variable.",
    ),
    "R015": RuleSpec(
        "R015",
        "Environment drift",
        Severity.WARNING,
        "A variable key is present in one .env.* file but missing from another.",
        "Synchronize key names across environment files.",
    ),
    "R016": RuleSpec(
        "R016",
        "Dockerfile secret baking",
        Severity.ERROR,
        "A Dockerfile ENV or ARG instruction declares a secret-looking variable.",
        "Pass secrets at runtime rather than baking them into image layers.",
    ),
    "R017": RuleSpec(
        "R017",
        "Undeclared infra reference",
        Severity.WARNING,
        "CI, Compose, or Kubernetes references a variable not in canonical env declarations.",
        "Declare the variable in .env.example or Kubernetes ConfigMap/Secret.",
    ),
    "R018": RuleSpec(
        "R018",
        "Deprecated or expired variable",
        Severity.INFO,
        "A variable is annotated as deprecated or expired in comments.",
        "Migrate away from the deprecated variable.",
    ),
}


def get_rule_spec(rule_id: str) -> RuleSpec | None:
    """Return the ``RuleSpec`` for ``rule_id`` (case-insensitive), if defined."""
    return RULE_CATALOG.get(rule_id.upper())
