import pytest

from ru_pii_guard import find, normalize


@pytest.mark.parametrize(
    ("kind", "label", "value"),
    [
        ("inn", "ИНН", "500100732259"),
        ("snils", "", "112-233-445 95"),
        ("ogrn", "ОГРН", "1027700132195"),
        ("ogrnip", "", "304500116000157"),
        ("kpp", "КПП", "1234AZ001"),
        ("bik", "БИК", "044525225"),
        ("account", "р/с", "40702810200000000001"),
        ("card", "", "4111 1111 1111 1111"),
        ("oms", "полис ОМС", "1234567890123452"),
        ("passport", "", "45 12 345678"),
        ("phone", "", "8 (912) 345-67-89"),
        ("email", "", "Dev+x@Example.org"),
        ("iban", "", "GB82 WEST 1234 5698 7654 32"),
    ],
)
def test_spans(kind, label, value):
    text = f"📎 {label}\n{value}."
    (match,) = find(text)
    assert (match.kind, match.value) == (kind, normalize(kind, value))
    assert text[match.start : match.end] == value
    assert match.value not in repr(match)


def test_contract_and_adjacent_fields():
    text = (
        "7707083893 — номер договора № 7707083893; ИНН 7707\n083893, "
        "тел. +7 912 345-67-89; ИНН 7707083894"
    )
    matches = find(text)
    assert [m.kind for m in matches] == ["inn", "inn", "phone", "inn"]
    assert [m.confidence for m in matches] == [1, 1, 0.98, 0.5]
    assert matches[0].start == 0 and matches[-1].end == len(text)


def test_checksum_context_and_overlap():
    text = "БИК 044525225, счёт 40702810200000000001; паспорт 7707083893"
    bank, account, passport = find(text)
    assert (bank.kind, account.kind, passport.kind) == ("bik", "account", "passport")
    assert account.confidence == 1
    assert find("счёт 40702810200000000001")[0].confidence == 0.5
    assert find("4111111111111111@example.org")[0].kind == "email"
    assert not find("договор № 1234567890")


def test_large_text():
    assert not find("а" * (1024 * 1024))


def test_overlong_email_and_nearby_valid_field():
    text = "a@" + "long." * 60 + "example; ИНН 7707083893"
    assert [m.kind for m in find(text)] == ["inn"]


@pytest.mark.parametrize(
    "text",
    [
        "паспорт серия 4512 номер 345678",
        "паспорт 45 12 № 345678",
        "Паспорт РФ: серия 4512, номер 345678",
        "паспорт 4512 N 345678",
        "серия 45 12 номер 345678",
    ],
)
def test_passport_with_word_or_number_sign(text):
    (match,) = find(text)
    assert (match.kind, match.value) == ("passport", "4512345678")


def test_passport_words_do_not_leak_into_other_numbers():
    assert not find("договор № 4512345678")
    assert not find("счёт № 45 12")


def test_product_codes_are_not_identifiers():
    for text in (
        "Артикул 9876543210",
        "штрихкод 9876543210",
        "SKU 9876543210",
        "код товара 9876543210",
    ):
        assert not find(text)
