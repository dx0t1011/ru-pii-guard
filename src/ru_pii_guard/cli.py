"""UTF-8 command-line interface with value-free diagnostics."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from contextlib import ExitStack
from dataclasses import asdict
from importlib import import_module
from pathlib import Path
from typing import NoReturn

from .finder import find
from .masker import mask, unmask
from .validators import validate


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # argparse's default diagnostics quote untrusted command-line arguments.
        raise ValueError("Invalid arguments")


def _parser() -> argparse.ArgumentParser:
    parser = _Parser(prog="ru-pii-guard", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("find", "mask", "unmask"):
        sub = commands.add_parser(name)
        sub.add_argument("file", help="UTF-8 file or - for stdin")
        sub.add_argument("-o", help="output file (default: stdout)")
        if name != "find":
            sub.add_argument("--map", required=True, type=Path, help="local JSON mapping")
    check = commands.add_parser("validate")
    check.add_argument("--kind", required=True)
    check.add_argument("--bik", help="bank BIK for account validation")
    check.add_argument("value")
    bench = commands.add_parser("benchmark")
    bench.add_argument("--report", type=Path, required=True)
    return parser


def _json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def _write(files: dict[Path, str]) -> None:
    with ExitStack() as stack:
        staged = []
        for destination, content in files.items():
            with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
                tmp = Path(stream.name)
                stack.callback(tmp.unlink, missing_ok=True)
                stream.write(content.encode("utf-8"))
            staged.append((tmp, destination))
        for tmp, destination in staged:
            os.replace(tmp, destination)


def _same_file(a: Path, b: Path) -> bool:
    return a.resolve() == b.resolve() or (a.exists() and b.exists() and a.samefile(b))


def main(argv: list[str] | None = None) -> int:
    """Run a command. Exit codes 0, 1 and 2 mean success, input error and invalid value."""
    try:
        args = _parser().parse_args(argv)
        if args.command == "validate":
            return 0 if validate(args.kind, args.value, bik=args.bik) else 2
        if args.command == "benchmark":
            # The packaged benchmark implements the same entry point as the repository script.
            bench = import_module("ru_pii_guard.benchmark")
            print(bench.run(args.report))
            return 0

        source = None if args.file == "-" else Path(args.file)
        output = None if args.o in (None, "-") else Path(args.o)
        if args.command != "find" and any(
            p is not None and _same_file(args.map, p) for p in (source, output)
        ):
            raise ValueError("Mapping requires a separate file")
        data = sys.stdin.buffer.read() if source is None else source.read_bytes()
        source_text = data.decode("utf-8")
        files: dict[Path, str] = {}
        if args.command == "find":
            result = _json([asdict(match) for match in find(source_text)])
        elif args.command == "mask":
            result, mapping = mask(source_text)
            files[args.map] = _json(mapping)
        else:
            mapping = json.loads(args.map.read_text(encoding="utf-8"))
            if not isinstance(mapping, dict) or not all(
                isinstance(v, str) for v in mapping.values()
            ):
                raise ValueError("Invalid mapping")
            result = unmask(source_text, mapping)
        if output is not None:
            files[output] = result
        _write(files)
        if output is None:
            sys.stdout.buffer.write(result.encode("utf-8"))
        return 0
    except (OSError, ValueError, ImportError, RecursionError):
        print("Invalid input or unavailable file.", file=sys.stderr)
        return 1
