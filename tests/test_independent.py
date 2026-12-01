import json
from pathlib import Path

from ru_pii_guard.benchmark import evaluate

INDEPENDENT = Path(__file__).parent.parent / "benchmark" / "independent" / "dataset"


def test_independent_corpus_scores_above_threshold():
    report = evaluate(INDEPENDENT)
    assert report["documents"] >= 13
    assert report["overall"]["f1"] >= 0.9


def test_independent_labels_are_valid():
    for line in (INDEPENDENT / "labels.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        text = (INDEPENDENT / record["doc"]).read_text(encoding="utf-8")
        for span in record["spans"]:
            assert 0 <= span["start"] < span["end"] <= len(text)
