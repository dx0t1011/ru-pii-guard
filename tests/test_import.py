from importlib.metadata import version

import ru_pii_guard


def test_version() -> None:
    assert version("ru-pii-guard") == ru_pii_guard.__version__ == "0.1.0"


def test_public_api() -> None:
    for name in ("find", "mask", "unmask", "redact", "validate", "normalize"):
        assert callable(getattr(ru_pii_guard, name))
