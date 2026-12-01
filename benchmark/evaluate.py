"""Evaluate a generated dataset and print a Markdown table."""

import argparse
from pathlib import Path

from ru_pii_guard.benchmark import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).parent / "dataset")
    parser.add_argument("--report", type=Path, default=Path(__file__).parent / "report.json")
    args = parser.parse_args()
    print(run(args.report, dataset=args.dataset))
