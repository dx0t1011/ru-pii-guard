"""Reversible pseudonymization and irreversible redaction."""

from __future__ import annotations

import re
from collections import Counter

from .finder import find

_TOKEN = re.compile(r"\[([A-Z]+_[1-9][0-9]*)\]")


def mask(text: str) -> tuple[str, dict[str, str]]:
    """Replace identical source spellings with stable per-kind placeholders."""
    reserved = set(_TOKEN.findall(text))
    counters: Counter[str] = Counter()
    tokens: dict[tuple[str, str], str] = {}
    mapping: dict[str, str] = {}
    parts: list[str] = []
    end = 0
    for match in find(text):
        raw = text[match.start : match.end]
        identity = (match.kind, raw)
        if identity not in tokens:
            while True:
                counters[match.kind] += 1
                token = f"{match.kind.upper()}_{counters[match.kind]}"
                if token not in reserved:
                    break
            tokens[identity] = token
            mapping[token] = raw
        parts.extend((text[end : match.start], "[" + tokens[identity] + "]"))
        end = match.end
    parts.append(text[end:])
    return "".join(parts), mapping


def unmask(text: str, mapping: dict[str, str]) -> str:
    """Restore recognized placeholders in one pass, leaving unknown tokens intact."""
    return _TOKEN.sub(lambda m: mapping.get(m[1], m[0]), text)


def redact(text: str, replacement: str = "[REDACTED]") -> str:
    """Replace every detected span with literal replacement text."""
    parts: list[str] = []
    end = 0
    for match in find(text):
        parts.extend((text[end : match.start], replacement))
        end = match.end
    parts.append(text[end:])
    return "".join(parts)
