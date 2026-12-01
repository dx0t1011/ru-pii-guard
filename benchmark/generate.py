"""Generate the annotated benchmark corpus from a fixed seed."""

import argparse
from pathlib import Path

from ru_pii_guard._dataset import DEFAULT_SEED, generate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path(__file__).parent / "dataset")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    generate(args.dataset, args.seed)
