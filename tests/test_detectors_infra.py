"""Tests for tree-sitter loader, AST bounds, and literal fallback scanner."""

from __future__ import annotations

from ambit.detectors.ast_utils import iter_nodes, unquote_literal
from ambit.detectors.fallback import scan_literal_fallback
from ambit.detectors.ts_loader import available_grammars, create_parser


def test_available_grammars_all_pinned_loaded() -> None:
    """Verify all 12 pinned grammars load without network access."""
    grammars = available_grammars()
    assert len(grammars) == 12
    assert all(grammars.values())
    assert create_parser("nonexistent_lang") is None


def test_iter_nodes_enforces_max_depth() -> None:
    """Verify iter_nodes stops descending past max_depth."""
    parser = create_parser("python")
    assert parser is not None
    tree = parser.parse(b"a = (1 + (2 + (3 + 4)))\n")
    shallow = list(iter_nodes(tree.root_node, max_depth=2))
    deep = list(iter_nodes(tree.root_node, max_depth=50))
    assert len(shallow) < len(deep)


def test_unquote_literal_rejects_interpolation() -> None:
    """Verify unquote_literal extracts plain literals and rejects templates."""
    assert unquote_literal('"DATABASE_URL"') == "DATABASE_URL"
    assert unquote_literal("'PORT'") == "PORT"
    assert unquote_literal('"PREFIX_${VAR}"') is None
    assert unquote_literal("variable_name") is None


def test_scan_literal_fallback_detects_common_patterns() -> None:
    """Verify fallback scanner detects literal reads with confidence 0.7."""
    sample = (
        'url = os.getenv("DATABASE_URL")\n'
        "port = process.env.PORT\n"
        'secret = os.Getenv("API_SECRET")\n'
    )
    uses = scan_literal_fallback("fake.txt", sample)
    assert [u.name for u in uses] == ["DATABASE_URL", "PORT", "API_SECRET"]
    assert all(u.confidence == 0.7 for u in uses)
