import json
from itertools import product

import pytest

from ru_pii_guard import mask, redact, unmask

FIELDS = [
    "ИНН 7707083893",
    "тел. 8 (912) 345-67-89",
    "E@Example.org",
    "паспорт 45 12 345678",
    "СНИЛС 112-233-445 95",
]


@pytest.mark.parametrize(
    ("left", "right"), list(product(FIELDS, repeat=2)), ids=[f"document-{i}" for i in range(25)]
)
def test_round_trip(left, right):
    source = f"📎 {left}\nПолучатель: {right}\r\n"
    masked, mapping = mask(source)
    assert source != masked
    assert unmask(masked, json.loads(json.dumps(mapping))) == source


def test_repetition_collision_and_unknown():
    source = "[INN_1] 7707083893; ИНН 7707083893; ИНН 7707 083893"
    masked, mapping = mask(source)
    assert masked == "[INN_1] [INN_2]; ИНН [INN_2]; ИНН [INN_3]"
    assert unmask(masked + "[UNKNOWN_1]", mapping) == source + "[UNKNOWN_1]"
    assert unmask("[INN_1]", {"INN_1": "[INN_2]", "INN_2": "x"}) == "[INN_2]"


def test_redaction():
    source = "ИНН 7707083893, тел. 8 (912) 345-67-89"
    assert redact(source) == "ИНН [REDACTED], тел. [REDACTED]"
    assert redact(source, r"\1") == r"ИНН \1, тел. \1"
    assert mask("без реквизитов") == ("без реквизитов", {})
    assert redact("") == ""
