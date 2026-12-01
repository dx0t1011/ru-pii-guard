"""Validation and normalization of Russian identifiers."""

from __future__ import annotations

from collections.abc import Iterable

KINDS: frozenset[str] = frozenset(
    {
        "inn",
        "snils",
        "ogrn",
        "ogrnip",
        "kpp",
        "bik",
        "account",
        "card",
        "oms",
        "passport",
        "phone",
        "email",
        "iban",
    }
)


def normalize(kind: str, value: str) -> str:
    """Return the canonical form of ``value`` for ``kind``.

    Raises:
        ValueError: on an unknown kind or a value that cannot be normalized.
    """
    raise NotImplementedError("T2: implement normalize")


def validate(kind: str, value: str) -> bool:
    """Return ``True`` when ``value`` passes control-sum/structure checks for ``kind``.

    Raises:
        ValueError: on an unknown kind.
    """
    raise NotImplementedError("T2: implement validate")


def supported_kinds() -> Iterable[str]:
    """Return every identifier kind this release supports."""
    return sorted(KINDS)
