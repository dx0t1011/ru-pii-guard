"""Score documents by one-to-one, same-kind overlap of half-open spans."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypedDict

from ._dataset import DEFAULT_SEED, generate
from .finder import find
from .validators import KINDS


class Metrics(TypedDict):
    tp: int
    fp: int
    fn: int
    precision: float
    recall: float
    f1: float


class Report(TypedDict):
    documents: int
    kinds: dict[str, Metrics]
    overall: Metrics


def _metrics(tp: int, fp: int, fn: int) -> Metrics:
    return Metrics(
        tp=tp,
        fp=fp,
        fn=fn,
        precision=tp / (tp + fp) if tp + fp else 0.0,
        recall=tp / (tp + fn) if tp + fn else 0.0,
        f1=2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0,
    )


def _count(predicted: list[tuple[int, int]], expected: list[tuple[int, int]]) -> int:
    available = sorted(expected, key=lambda span: span[1])
    hits = 0
    for start, end in sorted(predicted, key=lambda span: span[1]):
        for i, (left, right) in enumerate(available):
            if start < right and left < end:
                available.pop(i)
                hits += 1
                break
    return hits


def evaluate(directory: Path) -> Report:
    """Evaluate every labeled document, including kinds absent from predictions."""
    counts = {kind: [0, 0, 0] for kind in sorted(KINDS)}
    documents = 0
    for line in (directory / "labels.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        path = directory / record["doc"]
        text = path.read_bytes().decode("utf-8")
        gold = record["spans"]
        if any(s["kind"] not in KINDS or not 0 <= s["start"] < s["end"] <= len(text) for s in gold):
            raise ValueError("Invalid benchmark span")
        matches = find(text)
        for kind, values in counts.items():
            predicted = [(m.start, m.end) for m in matches if m.kind == kind]
            expected = [(s["start"], s["end"]) for s in gold if s["kind"] == kind]
            tp = _count(predicted, expected)
            values[0] += tp
            values[1] += len(predicted) - tp
            values[2] += len(expected) - tp
        documents += 1
    return Report(
        documents=documents,
        kinds={k: _metrics(*v) for k, v in counts.items()},
        overall=_metrics(*(sum(column) for column in zip(*counts.values()))),
    )


def markdown(report: Report) -> str:
    """Render the raw metrics as a GitHub-flavored Markdown table."""
    rows = [
        "| Kind | TP | FP | FN | Precision | Recall | F1 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for kind, m in [*report["kinds"].items(), ("overall", report["overall"])]:
        rows.append(
            f"| {kind} | {m['tp']} | {m['fp']} | {m['fn']} | "
            f"{m['precision']:.4f} | {m['recall']:.4f} | {m['f1']:.4f} |"
        )
    return "\n".join(rows)


def run(report_path: Path, dataset: Path | None = None, seed: int = DEFAULT_SEED) -> str:
    """Write JSON and return Markdown, generating a temporary corpus when needed."""
    with TemporaryDirectory() as tmp:
        if dataset is None:
            dataset = Path(tmp)
            generate(dataset, seed)
        report = evaluate(dataset)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return markdown(report)
