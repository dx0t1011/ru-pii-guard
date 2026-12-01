"""Find typed spans using field labels, display formats and check digits."""

from __future__ import annotations

import re

from .model import Match
from .validators import EMAIL, normalize, validate

_LABELS = {
    "inn": r"инн(?:\s+(?:плательщика|получателя|организации))?|inn",
    "snils": r"снилс|snils|страховой\s+номер",
    "ogrn": r"огрн",
    "ogrnip": r"огрнип",
    "kpp": r"кпп(?:\s+организации)?|код\s+причины\s+постановки\s+на\s+уч[её]т",
    "bik": r"бик(?:\s+банка)?|bic|банковский\s+идентификационный\s+код",
    "account": r"р\s*/\s*с|расч[её]тный\s+сч[её]т|сч[её]т",
    "card": r"(?:банковская\s+)?карт[аы]|card",
    "oms": r"(?:полис\s+)?омс|енп|номер\s+полиса",
    "passport": r"паспорт(?:\s+рф)?|серия\s+и\s+номер",
    "phone": r"телефон|тел\.?|моб\.?|phone",
}
_LENGTHS = {
    "inn": (12, 10),
    "snils": (11,),
    "ogrn": (13,),
    "ogrnip": (15,),
    "bik": (9,),
    "account": (20,),
    "oms": (16,),
    "passport": (10,),
    "card": (19, 18, 17, 16),
}
_DIGIT = r"[0-9]"
_SEP = r"[\s-]{0,3}"


def _number(length: int) -> str:
    return rf"{_DIGIT}(?:{_SEP}{_DIGIT}){{{length - 1}}}"


_PHONE = r"(?:\+7|[78])[\s-]{0,3}\(?[0-9]{3}\)?[\s-]{0,3}[0-9]{3}(?:[\s-]{0,3}[0-9]{2}){2}"
_FORMATS = {kind: "|".join(map(_number, sizes)) for kind, sizes in _LENGTHS.items()}
_FORMATS.update(phone=_PHONE, kpp=rf"{_number(4)}{_SEP}[A-Z0-9]{{2}}{_SEP}[0-9]{{3}}")


# Prefer a complete compact field to a longer interpretation across whitespace.
def _field(kind: str) -> str:
    compact = "|".join(rf"[0-9]{{{n}}}" for n in _LENGTHS.get(kind, ()))
    return (compact + r"(?![\w-])|" if compact else "") + _FORMATS[kind]


_FIELDS = {
    kind: re.compile(
        rf"(?<!\w)(?:{label})(?![а-яa-z])[\s.:№#=-]{{0,16}}"
        rf"(?P<value>{_field(kind)})(?!\w)",
        re.I,
    )
    for kind, label in _LABELS.items()
}
_BARE = {
    "email": re.compile(rf"(?<![\w.+%@-])(?=[^@\s]{{1,64}}@)(?:{EMAIL})(?![\w@-])"),
    "iban": re.compile(
        r"(?<!\w)[A-Za-z]{2}[0-9]{2}(?:[A-Za-z0-9]{11,30}|"
        r"(?:[ \u00a0][A-Z0-9]{4}){2,7}[ \u00a0][A-Z0-9]{1,4})(?!\w)"
    ),
    "phone": re.compile(rf"(?<![\w+]){_PHONE}(?!\w)"),
    "snils": re.compile(r"(?<!\w)(?:[0-9]{3}[-\s]{1,3}){2}[0-9]{3}[-\s]{1,3}[0-9]{2}(?!\w)"),
    "inn": re.compile(r"(?<!\w)[0-9]{4}[\s-]{1,3}(?:[0-9]{8}|[0-9]{6})(?!\w)"),
    "passport": re.compile(
        r"(?<!\w)(?P<value>(?:[0-9]{4}|[0-9]{2}[\s-]{1,3}[0-9]{2}),?"
        r"(?:[\s-]{1,3}(?:номер|№|N)[\s-]{0,3}|[\s-]{1,3})"
        r"[0-9]{6})(?!\w)",
        re.I,
    ),
    "card": re.compile(r"(?<!\w)(?:[0-9]{4}[-\s]{1,3}){3}[0-9]{4}(?:[-\s]{0,3}[0-9]{1,3})?(?!\w)"),
}
_COMPACT = re.compile(r"(?<!\w)[0-9]{10,20}(?!\w)")
_BY_LENGTH = {
    10: "inn",
    11: "snils",
    12: "inn",
    13: "ogrn",
    15: "ogrnip",
    16: "card",
    17: "card",
    18: "card",
    19: "card",
    20: "account",
}
_NEGATIVE = re.compile(
    r"(?:договор[а-я]*|заказ[а-я]*|накладн[а-я]*|за[яа]вк[а-я]*|артикул[а-я]*|"
    r"штрих[-\s]?код|sku|код\s+товара|invoice|лицевой\s+сч[её]т(?:\s+жкх)?)"
    r"(?:\s+номер)?[\s№:#-]*$",
    re.I,
)
_STRUCTURAL = {"phone": 0.98, "email": 0.98, "passport": 0.75, "bik": 0.8, "kpp": 0.8}


def find(text: str) -> list[Match]:
    """Return original offsets in order, preferring longer spans and explicit labels."""
    candidates: list[tuple[int, Match]] = []
    bank_at = {
        m.start("value"): normalize("bik", m.group("value")) for m in _FIELDS["bik"].finditer(text)
    }

    def add(kind: str, start: int, end: int, priority: int, bare_digits: bool = False) -> None:
        raw = text[start:end]
        try:
            value = normalize(kind, raw)
        except ValueError:
            return
        if kind in _STRUCTURAL:
            confidence = _STRUCTURAL[kind]
        else:
            bank = None
            if kind == "account":
                nearby = [i for i in range(max(0, start - 160), end + 160) if i in bank_at]
                if len({bank_at[i] for i in nearby}) == 1:
                    bank = bank_at[nearby[0]]
            valid = validate(kind, value, bik=bank)
            if bare_digits and not valid and kind in {"inn", "snils"}:
                return
            confidence = 1.0 if valid else 0.5
        candidates.append((priority, Match(kind, value, start, end, confidence)))

    for kind, pattern in _FIELDS.items():
        for m in pattern.finditer(text):
            add(kind, *m.span("value"), 3)
    for kind, pattern in _BARE.items():
        for m in pattern.finditer(text):
            span = m.span("value") if "value" in m.re.groupindex else m.span()
            add(kind, *span, 2, bare_digits=kind == "inn")
    for m in _COMPACT.finditer(text):
        digit_kind = _BY_LENGTH.get(m.end() - m.start())
        if digit_kind and not _NEGATIVE.search(text[max(0, m.start() - 48) : m.start()]):
            add(digit_kind, *m.span(), 2 if digit_kind == "snils" else 1, bare_digits=True)

    # Occupied offsets avoid quadratic pairwise interval comparisons.
    candidates.sort(key=lambda c: (c[1].start - c[1].end, -c[0], -c[1].confidence, c[1].start))
    occupied = bytearray(len(text))
    selected = []
    for _, match in candidates:
        if not any(occupied[match.start : match.end]):
            occupied[match.start : match.end] = b"\x01" * (match.end - match.start)
            selected.append(match)
    return sorted(selected, key=lambda match: match.start)
