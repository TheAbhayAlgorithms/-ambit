"""Hypothesis property tests proving the tokenizer never returns raw values."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from ambit.valueblind import tokenize_dotenv

_KEY_ST = st.from_regex(r"[A-Z][A-Z0-9_]{2,15}", fullmatch=True)
_VAL_ST = st.from_regex(r"CANARY_[A-Za-z0-9_]{8,24}", fullmatch=True)


@given(key=_KEY_ST, val=_VAL_ST, quoted=st.booleans(), export_prefix=st.booleans())
@settings(max_examples=60)
def test_property_tokenizer_never_returns_raw_value(
    key: str,
    val: str,
    quoted: bool,
    export_prefix: bool,
) -> None:
    """Property: TokenEntry and its repr never contain the input raw value."""
    prefix = "export " if export_prefix else ""
    formatted_val = f'"{val}"' if quoted else val
    line = f"{prefix}{key}={formatted_val}\n"

    seen: list[str] = []
    entries = tokenize_dotenv(line, on_raw_value=seen.append)
    assert len(entries) == 1
    assert entries[0].key == key
    assert seen == [val]
    assert val not in repr(entries)
