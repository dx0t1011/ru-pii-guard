"""Data structures shared across the package."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Match:
    """A single identifier occurrence found in text.

    ``value`` is normalized, while ``start`` and ``end`` index the original text.
    """

    kind: str
    value: str
    start: int
    end: int
    confidence: float = 1.0
