"""Unit tests for the key-only dotenv tokenizer."""

from __future__ import annotations

from ambit.valueblind import ValueShape, tokenize_dotenv


def test_tokenizer_handles_export_quotes_comments_and_multiline() -> None:
    """Verify dotenv syntax support without retaining any raw values."""
    canary = "CANARY_SECRET_9f3a"
    content = (
        "# Header comment\n"
        f"export API_KEY={canary} # inline comment\n"
        "SINGLE='literal_${NO_INTERP}'\n"
        'DOUBLE="prefix_${BASE_URL:-http://localhost:8000}"\n'
        'MULTILINE="line1\n'
        'line2"\n'
        "EMPTY=\n"
    )

    seen_by_hook: list[str] = []
    entries = tokenize_dotenv(content, on_raw_value=seen_by_hook.append)

    keys = [entry.key for entry in entries]
    assert keys == ["API_KEY", "SINGLE", "DOUBLE", "MULTILINE", "EMPTY"]

    api_entry, single_entry, double_entry, multi_entry, empty_entry = entries
    assert api_entry.line_number == 2
    assert api_entry.meta.shape == ValueShape.TOKEN_LIKE
    assert api_entry.meta.is_quoted is False

    assert single_entry.meta.is_quoted is True
    assert single_entry.meta.has_interpolation is False

    assert double_entry.meta.is_quoted is True
    assert double_entry.meta.has_interpolation is True

    assert multi_entry.meta.is_multiline is True
    assert empty_entry.meta.is_empty is True

    assert canary in seen_by_hook
    assert canary not in repr(entries)
