"""Locate identifier occurrences inside free text."""

from __future__ import annotations

from .model import Match


def find(text: str) -> list[Match]:
    """Return every identifier occurrence in ``text``, without overlaps."""
    raise NotImplementedError("T3: implement find")
