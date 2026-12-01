import json
import subprocess
import sys

import pytest


def cli(*args, data=b""):
    return subprocess.run(
        [sys.executable, "-m", "ru_pii_guard", *map(str, args)],
        input=data,
        capture_output=True,
        check=False,
    )


def test_pipe_and_file_round_trip(tmp_path):
    source = "ИНН 7707083893\r\nтел. 8 (912) 345-67-89\r\n".encode()
    mapping = tmp_path / "map.json"
    target = tmp_path / "masked"
    result = cli("mask", "-", "--map", mapping, "-o", target, data=source)
    assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")
    assert set(json.loads(mapping.read_bytes())) == {"INN_1", "PHONE_1"}
    assert target.read_bytes().count(b"\r\n") == 2
    assert cli("unmask", target, "--map", mapping).stdout == source
    result = cli("find", "-", data=source)
    assert [m["kind"] for m in json.loads(result.stdout)] == ["inn", "phone"]


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (["validate", "--kind", "inn", "7707083893"], 0),
        (["validate", "--kind", "inn", "7707083894"], 2),
        (["validate", "--kind", "private-argument", "private-value"], 1),
        (["private-command"], 1),
        (["find", "private-path"], 1),
        (["mask", "private-path"], 1),
        (["find", "-", "--private-option"], 1),
    ],
)
def test_exit_codes_and_diagnostics(args, code):
    result = cli(*args)
    assert result.returncode == code
    assert result.stderr in (b"", b"Invalid input or unavailable file.\n")


def test_mapping_errors_and_collisions(tmp_path):
    path = tmp_path / "mapping"
    for data in [b"private-value", b"[]", b'{"a": 1}']:
        path.write_bytes(data)
        assert cli("unmask", "-", "--map", path).returncode == 1
    assert cli("mask", path, "--map", path).returncode == 1
    assert cli("mask", "-", "-o", path, "--map", path).returncode == 1
    assert cli("find", "-", data=b"\xff").returncode == 1
    assert cli("benchmark", "--help").returncode == 0


def test_unwritable_second_destination_preserves_existing_map(tmp_path):
    mapping = tmp_path / "keys.json"
    mapping.write_text("{}")
    result = cli("mask", "-", "--map", mapping, "-o", tmp_path, data=b"qa@example.org")
    assert result.returncode == 1
    assert mapping.read_text() == "{}"
    assert list(tmp_path.iterdir()) == [mapping]
