import pytest

from ru_pii_guard import normalize, validate
from ru_pii_guard.validators import supported_kinds

VALID = {
    "inn": ["7707 083893", "500100732259", "7812-011129"],
    "snils": ["112-233-445 95", "12345678964", "98765432183"],
    "ogrn": ["1027700132195", "10277 39704772", "1111111111110"],
    "ogrnip": ["304500116000157", "321770000012340", "31977000054321-0"],
    "card": ["4111 1111 1111 1111", "5555555555554444", "4000000000000000006"],
    "iban": [
        "GB82 WEST 1234 5698 7654 32",
        "de89370400440532013000",
        "FR1420041010050500013M02606",
    ],
    "oms": ["1234567890123452", "0123456789012347", "9876543210987658"],
    "account": ["40702810200000000001", "40702810500000000002", "40702810800000000003"],
    "bik": ["044525225", "012 345 678", "123456789"],
    "kpp": ["770701001", "1234-aZ-001", "001234567"],
    "passport": ["45 12 345678", "1234 654321", "1111222222"],
    "phone": ["+7 (912) 345-67-89", "89123456789", "79123456789"],
    "email": ["A.B+test@Example.org", "dev-test@sub.example.net", "x@example.com"],
}


@pytest.mark.parametrize("kind", sorted(VALID))
def test_reference_vectors(kind):
    for source in VALID[kind]:
        canonical = normalize(kind, source)
        assert normalize(kind, canonical) == canonical
        assert validate(kind, source, bik="044525225")
        if kind in {"inn", "snils", "ogrn", "ogrnip", "card", "oms", "account"}:
            broken = canonical[:-1] + str((int(canonical[-1]) + 1) % 10)
        elif kind == "iban":
            broken = canonical[:2] + "00" + canonical[4:]
        else:
            broken = canonical + "!"
        assert not validate(kind, broken, bik="044525225")


def test_canonical_forms_and_account_context():
    assert set(supported_kinds()) == set(VALID)
    assert normalize("email", VALID["email"][0]) == "A.B+test@example.org"
    assert normalize("phone", VALID["phone"][1]) == "+79123456789"
    assert not validate("account", VALID["account"][0])
    assert not validate("account", VALID["account"][0], bik="wrong")
    assert not validate("account", VALID["account"][0], bik="044525226")


def test_no_input_in_errors():
    for call in (validate, normalize):
        with pytest.raises(ValueError, match="^Unknown identifier kind$"):
            call("secret", "private")
    with pytest.raises(ValueError, match="^Invalid identifier structure$"):
        normalize("inn", "private")


def test_passport_normalize_accepts_interleaved_words():
    for value in ("4512 номер 345678", "45 12 № 345678", "4512, номер 345678", "4512 N 345678"):
        assert normalize("passport", value) == "4512345678"


def test_passport_normalize_rejects_foreign_characters():
    with pytest.raises(ValueError):
        normalize("passport", "4512345678!")
