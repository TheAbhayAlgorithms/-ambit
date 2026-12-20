"""Unit tests for ValueMeta classification and Redacted wrapper."""

from __future__ import annotations

import json
import pickle

from ambit.valueblind import (
    REDACTED_TEXT,
    LengthBucket,
    Redacted,
    ValueShape,
    classify_value,
    redacted_json_default,
)


def test_classify_value_shapes() -> None:
    """Verify shape and placeholder classification without retaining raw text."""
    empty_meta = classify_value("")
    assert empty_meta.is_empty is True
    assert empty_meta.shape == ValueShape.EMPTY
    assert empty_meta.length_bucket == LengthBucket.ZERO

    url_meta = classify_value("https://fake.example.invalid/db")
    assert url_meta.shape == ValueShape.PLACEHOLDER
    assert url_meta.looks_like_placeholder is True

    real_url = classify_value("postgres://localhost:5432/appdb")
    assert real_url.shape == ValueShape.URL
    assert real_url.looks_like_placeholder is False

    num_meta = classify_value("5432")
    assert num_meta.shape == ValueShape.NUMBER
    assert num_meta.length_bucket == LengthBucket.SHORT

    bool_meta = classify_value("true")
    assert bool_meta.shape == ValueShape.BOOLEAN

    path_meta = classify_value("/var/run/fake.sock")
    assert path_meta.shape == ValueShape.PATH

    token_meta = classify_value("CANARY_TOKEN_9f3a_not_real_123456")
    assert token_meta.shape == ValueShape.TOKEN_LIKE
    assert token_meta.length_bucket == LengthBucket.LONG


def test_redacted_never_exposes_wrapped_value() -> None:
    """Verify str, repr, format, pickle, and JSON forms of Redacted are ***."""
    canary = "CANARY_SECRET_9f3a"
    wrapped = Redacted(canary)

    assert str(wrapped) == REDACTED_TEXT
    assert repr(wrapped) == REDACTED_TEXT
    assert f"{wrapped}" == REDACTED_TEXT
    assert f"{wrapped:>10}" == REDACTED_TEXT

    unpickled = pickle.loads(pickle.dumps(wrapped))
    assert str(unpickled) == REDACTED_TEXT
    assert canary not in repr(pickle.dumps(wrapped))

    dumped = json.dumps({"secret": wrapped}, default=redacted_json_default)
    assert dumped == '{"secret": "***"}'
    assert canary not in dumped
