"""Reversible pseudonymization and irreversible redaction."""

from __future__ import annotations


def mask(text: str) -> tuple[str, dict[str, str]]:
    """Replace identifiers with ``[KIND_N]`` placeholders.

    Returns the masked text and a JSON-serializable mapping placeholder -> value.
    """
    raise NotImplementedError("T4: implement mask")


def unmask(text: str, mapping: dict[str, str]) -> str:
    """Restore placeholders from ``mapping``; unknown placeholders stay as is."""
    raise NotImplementedError("T4: implement unmask")


def redact(text: str, replacement: str = "[REDACTED]") -> str:
    """Irreversibly replace every identifier with ``replacement``."""
    raise NotImplementedError("T4: implement redact")
