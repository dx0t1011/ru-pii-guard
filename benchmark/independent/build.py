"""Build the hand-written independent corpus from marked sources."""

from __future__ import annotations

import json
import re
from pathlib import Path

from sources import SOURCES

_MARK = re.compile(r"⟦([a-z]+):(.*?)⟧", re.S)
_DATASET = Path(__file__).parent / "dataset"


def build(directory: Path = _DATASET) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    records = []
    for index, (_, source) in enumerate(SOURCES, 1):
        text = ""
        spans = []
        position = 0
        for match in _MARK.finditer(source):
            text += source[position : match.start()]
            position = match.end()
            start = len(text)
            text += match.group(2)
            spans.append({"kind": match.group(1), "start": start, "end": len(text)})
        text += source[position:]
        name = f"{index:02}.txt"
        (directory / name).write_text(text, encoding="utf-8")
        records.append(json.dumps({"doc": name, "spans": spans}, ensure_ascii=False))
    (directory / "labels.jsonl").write_text("\n".join(records) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
    print("built", _DATASET)
