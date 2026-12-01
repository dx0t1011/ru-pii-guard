import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from ru_pii_guard._dataset import generate
from ru_pii_guard.benchmark import evaluate

ROOT = Path(__file__).resolve().parents[1]
FROZEN_DIGEST = "fcd1c011343f4bee068121d38855ba3271a1bb52b4226fe79a54f10e7d85f211"


def digest(root):
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(path.relative_to(root).as_posix().encode() + b"\x00" + path.read_bytes())
    return h.hexdigest()


def test_frozen_corpus(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    generate(a)
    generate(b)
    assert digest(a) == digest(b) == FROZEN_DIGEST
    records = [json.loads(line) for line in (a / "labels.jsonl").read_text().splitlines()]
    assert len(records) == 250
    for record in records:
        kinds = [s["kind"] for s in record["spans"]]
        assert 2 <= len(set(kinds)) == len(kinds) <= 8
    generate(b, seed=2)
    assert digest(a) != digest(b)


def test_one_to_one_overlap_and_micro_average(tmp_path):
    text = "qa@example.org"
    (tmp_path / "x.txt").write_text(text)
    labels = [
        {"kind": "email", "start": 2, "end": 4},
        {"kind": "email", "start": 6, "end": 9},
        {"kind": "phone", "start": 1, "end": 2},
    ]
    records = [{"doc": "x.txt", "spans": labels}, {"doc": "x.txt", "spans": []}]
    (tmp_path / "labels.jsonl").write_text("\n".join(map(json.dumps, records)))
    report = evaluate(tmp_path)
    assert report["kinds"]["email"] == dict(tp=1, fp=1, fn=1, precision=0.5, recall=0.5, f1=0.5)
    assert report["overall"] == dict(tp=1, fp=1, fn=2, precision=0.5, recall=1 / 3, f1=0.4)


def test_cli_reproduces_report_outside_checkout(tmp_path):
    output = tmp_path / "report.json"
    proc = subprocess.run(
        [sys.executable, "-m", "ru_pii_guard", "benchmark", "--report", output],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )
    assert b"| overall |" in proc.stdout
    report = json.loads(output.read_bytes())
    assert report == json.loads((ROOT / "benchmark/report.json").read_bytes())
    for kind, m in report["kinds"].items():
        assert m["f1"] >= (0.85 if kind == "passport" else 0.95)


def test_invalid_annotation_is_reported_without_value(tmp_path):
    (tmp_path / "x.txt").write_text("private")
    record = {"doc": "x.txt", "spans": [{"kind": "email", "start": 2, "end": 99}]}
    (tmp_path / "labels.jsonl").write_text(json.dumps(record))
    with pytest.raises(ValueError, match="^Invalid benchmark span$"):
        evaluate(tmp_path)
