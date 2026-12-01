import json
import re
from pathlib import Path

from ru_pii_guard.benchmark import markdown

ROOT = Path(__file__).resolve().parents[1]


def test_examples_and_metrics():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    examples = [
        block
        for block in re.findall(r"^```python\n(.*?)^```", readme, re.M | re.S)
        if "docs-only" not in block
    ]
    assert len(examples) == 2
    for example in examples:
        exec(compile(example, "README.md", "exec"), {})
    report = json.loads((ROOT / "benchmark/report.json").read_bytes())
    assert markdown(report) in readme
