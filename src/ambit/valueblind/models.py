"""Value-blind metadata models for dotenv entries.

None of the types in this module can store raw variable values.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ValueShape(str, Enum):
    """Coarse structural classification of an environment variable value."""

    EMPTY = "empty"
    URL = "url"
    NUMBER = "number"
    BOOLEAN = "boolean"
    PATH = "path"
    TOKEN_LIKE = "token_like"
    PLACEHOLDER = "placeholder"
    OTHER = "other"


class LengthBucket(str, Enum):
    """Coarse length range without revealing exact character count."""

    ZERO = "0"
    SHORT = "1-8"
    MEDIUM = "9-32"
    LONG = "33-128"
    VERY_LONG = "129+"


@dataclass(frozen=True)
class ValueMeta:
    """Harmless structural flags describing a value without storing it."""

    is_empty: bool
    is_quoted: bool
    is_multiline: bool
    looks_like_placeholder: bool
    shape: ValueShape
    length_bucket: LengthBucket
    has_interpolation: bool = False


@dataclass(frozen=True)
class TokenEntry:
    """Key-only representation of a parsed dotenv variable declaration."""

    key: str
    line_number: int
    meta: ValueMeta
