"""Independent, seeded generation of synthetic Russian documents and gold spans."""

from __future__ import annotations

import json
import random
from pathlib import Path

DEFAULT_SEED = 20260101
_TITLES = (
    "Договор оказания услуг\nИсполнитель направляет реквизиты для оплаты.",
    "Резюме соискателя\nКонтакты для отдела кадров и данные анкеты.",
    "Квитанция ЖКХ\nСведения для перечисления платежа за отопление.",
    "Тема: согласование заявки\nДобрый день! Проверьте вложенные сведения.",
    "Справка по месту требования\nНастоящим подтверждаем сведения заявителя.",
)
_LABELS = {
    "inn": ("ИНН", "ИНН плательщика", ""),
    "snils": ("СНИЛС", "Страховой номер", ""),
    "ogrn": ("ОГРН", "Регистрационный номер", ""),
    "ogrnip": ("ОГРНИП", "Рег. №", ""),
    "bik": ("БИК", "БИК банка", "Банковский идентификационный код"),
    "kpp": ("КПП", "КПП организации", "Код причины постановки на учёт"),
    "account": ("Р/с", "Расчётный счёт", "Счёт получателя"),
    "card": ("Карта", "Номер карты", ""),
    "oms": ("ЕНП", "Полис ОМС", "Номер полиса"),
    "passport": ("Паспорт РФ", "Паспорт", "Серия и номер"),
    "phone": ("Тел.", "Для связи", ""),
    "email": ("E-mail", "Пишите", ""),
    "iban": ("IBAN", "Международный счёт", ""),
}


def _digits(rng: random.Random, n: int) -> str:
    return "".join(str(rng.randrange(10)) for _ in range(n))


def _inn(rng: random.Random) -> str:
    def check(s: str, weights: list[int]) -> str:
        return str(sum(int(c) * w for c, w in zip(s, weights)) % 11 % 10)

    weights = [2, 4, 10, 3, 5, 9, 4, 6, 8]
    if rng.randrange(2):
        s = "77" + _digits(rng, 7)
        return s + check(s, weights)
    s = "50" + _digits(rng, 8)
    s += check(s, [7] + weights)
    return s + check(s, [3, 7] + weights)


def _value(kind: str, rng: random.Random, bik: str) -> str:
    sep = rng.choice([" ", "\u00a0", "  ", "\n"])
    if kind == "inn":
        n = _inn(rng)
        return rng.choice([n, n, n[:4] + sep + n[4:]])
    if kind == "snils":
        n = _digits(rng, 9)
        k = sum(int(c) * w for c, w in zip(n, range(9, 0, -1))) % 101 % 100
        return rng.choice([n + f"{k:02}", f"{n[:3]}-{n[3:6]}-{n[6:]}{sep}{k:02}"])
    if kind in {"ogrn", "ogrnip"}:
        n = "12477" + _digits(rng, 7) if kind == "ogrn" else "32450" + _digits(rng, 9)
        return n + str(int(n) % (11 if kind == "ogrn" else 13) % 10)
    if kind == "kpp":
        return _digits(rng, 4) + rng.choice(["01", "50", "AZ"]) + _digits(rng, 3)
    if kind == "bik":
        return bik
    if kind == "account":
        n = "40702810" + "0" + _digits(rng, 11)
        weighted = sum(int(c) * w for c, w in zip(bik[-3:] + n, [7, 1, 3] * 8))
        return n[:8] + str(weighted * 3 % 10) + n[9:]
    if kind == "card":
        n = "4" + _digits(rng, rng.choice([14, 17]))
        subtotal = sum(
            sum(divmod(int(c) * (2 if i % 2 == 0 else 1), 10)) for i, c in enumerate(reversed(n))
        )
        n += str(-subtotal % 10)
        return rng.choice([n, sep.join(n[i : i + 4] for i in range(0, len(n), 4))])
    if kind == "oms":
        n = "77" + _digits(rng, 13)
        doubled = 2 * int(n[-1::-2])
        checksum = -(sum(map(int, n[1::2])) + sum(map(int, str(doubled)))) % 10
        return n + str(checksum)
    if kind == "passport":
        n = _digits(rng, 10)
        return rng.choice([n[:4] + sep + n[4:], n[:2] + sep + n[2:4] + sep + n[4:]])
    if kind == "phone":
        n = "9" + _digits(rng, 9)
        return rng.choice(["8" + n, "+7" + n, f"+7 ({n[:3]}) {n[3:6]}-{n[6:8]}-{n[8:]}"])
    if kind == "email":
        return "qa+" + _digits(rng, 5) + "@mail.example.org"
    # German IBAN: 18-digit BBAN, country numeric code 1314.
    bban = _digits(rng, 18)
    n = f"DE{98 - int(bban + '131400') % 97:02}" + bban
    return rng.choice([n, " ".join(n[i : i + 4] for i in range(0, len(n), 4))])


def generate(directory: Path, seed: int = DEFAULT_SEED) -> None:
    """Write 250 UTF-8 documents with independently recorded character offsets."""
    rng = random.Random(seed)
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for index in range(250):
        hard = index >= 200
        text = _TITLES[index % len(_TITLES)] + "\n"
        if hard:
            # Include checksum-valid distractors as well as arbitrary ten-digit numbers.
            serial = "7707083893" if index % 2 else _digits(rng, 10)
            text += f"Договор № {serial} от 12.04.2025. Лицевой счёт ЖКХ № {_digits(rng, 10)}.\n"
        bik = "04" + _digits(rng, 7)
        spans = []
        for kind in rng.sample(list(_LABELS), rng.randint(2, 8)):
            label = rng.choice(_LABELS[kind])
            text += label + rng.choice([": ", " № ", "\t", " "]) if label else ""
            start = len(text)
            raw = _value(kind, rng, bik)
            text += raw
            spans.append({"kind": kind, "start": start, "end": len(text)})
            text += rng.choice(["; ", ".\n", ", ", "\n"])
            if kind == "inn":
                text += "сумма 12 500,00 руб. "
        text += "\nПросьба проверить сведения."
        name = f"{index + 1:04}.txt"
        if hard:
            name = "decoys/" + name
        path = directory / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        records.append(json.dumps({"doc": name, "spans": spans}, ensure_ascii=False))
    (directory / "labels.jsonl").write_bytes(("\n".join(records) + "\n").encode("utf-8"))
