"""Offline structural and check-digit validation."""

from __future__ import annotations

import re
from collections.abc import Iterable

_SHAPES = {
    "inn": r"(?:[0-9]{10}|[0-9]{12})",
    "snils": r"[0-9]{11}",
    "ogrn": r"[0-9]{13}",
    "ogrnip": r"[0-9]{15}",
    "kpp": r"[0-9]{4}[0-9A-Z]{2}[0-9]{3}",
    "bik": r"[0-9]{9}",
    "account": r"[0-9]{20}",
    "card": r"[0-9]{16,19}",
    "oms": r"[0-9]{16}",
    "passport": r"[0-9]{10}",
    "phone": r"(?:\+7|[78])[0-9]{10}",
    "iban": r"[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}",
}

LOCAL_ATOM = r"[A-Za-z0-9!#$%&'*+/=?^_" + "\x60" + r"{|}~-]+"
DOMAIN_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
EMAIL = rf"{LOCAL_ATOM}(?:\.{LOCAL_ATOM})*@(?:{DOMAIN_LABEL}\.)+[A-Za-z]{{2,63}}"
KINDS = frozenset(_SHAPES) | {"email"}


def normalize(kind: str, value: str) -> str:
    """Canonicalize display separators and case, checking the resulting shape."""
    if kind not in KINDS:
        raise ValueError("Unknown identifier kind")
    value = value.strip()
    if kind == "email":
        if len(value) <= 254 and re.fullmatch(EMAIL, value):
            local, domain = value.split("@")
            if len(local) <= 64:
                return local + "@" + domain.lower()
    else:
        if kind == "passport":
            # Real forms interleave words: "серия 4512 номер 345678", "45 12 № 345678".
            compact = re.sub(r"(?i)номер|\bN\b|№|[\s,.\-]", "", value)
        else:
            compact = re.sub(r"[\s()-]", "", value)
        if compact.isascii():
            compact = compact.upper()
            if re.fullmatch(_SHAPES[kind], compact):
                return "+7" + compact[-10:] if kind == "phone" else compact
    raise ValueError("Invalid identifier structure")


def _inn_digit(number: str, weights: tuple[int, ...]) -> int:
    return sum(int(d) * w for d, w in zip(number, weights)) % 11 % 10


def validate(kind: str, value: str, *, bik: str | None = None) -> bool:
    """Check structure and checksum. Customer accounts require their bank's BIK."""
    if kind not in KINDS:
        raise ValueError("Unknown identifier kind")
    try:
        number = normalize(kind, value)
        if kind == "account":
            if bik is None:
                return False
            bank = normalize("bik", bik)
            digits = bank[-3:] + number
            return sum(int(d) * (7, 1, 3)[i % 3] for i, d in enumerate(digits)) % 10 == 0
    except ValueError:
        return False

    if kind == "inn":
        weights = (2, 4, 10, 3, 5, 9, 4, 6, 8)
        if len(number) == 10:
            return _inn_digit(number, weights) == int(number[-1])
        return _inn_digit(number, (7, *weights)) == int(number[-2]) and _inn_digit(
            number, (3, 7, *weights)
        ) == int(number[-1])
    if kind == "snils":
        total = sum(int(d) * (9 - i) for i, d in enumerate(number[:9]))
        return total % 101 % 100 == int(number[-2:])
    if kind in {"ogrn", "ogrnip"}:
        modulus = 11 if kind == "ogrn" else 13
        return int(number[:-1]) % modulus % 10 == int(number[-1])
    if kind == "card":
        total = 0
        for i, char in enumerate(reversed(number)):
            digit = int(char) * (2 if i % 2 else 1)
            total += digit - 9 if digit > 9 else digit
        return total % 10 == 0
    if kind == "oms":
        body = number[:-1][::-1]
        doubled = str(2 * int(body[::2]))
        return sum(map(int, body[1::2] + doubled + number[-1])) % 10 == 0
    if kind == "iban":
        rotated = number[4:] + number[:4]
        decimal = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rotated)
        return int(decimal) % 97 == 1
    return True


def supported_kinds() -> Iterable[str]:
    """Return the supported kind names in stable order."""
    return sorted(KINDS)
