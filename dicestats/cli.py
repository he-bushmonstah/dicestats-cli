"""Command line entry point for dicestats."""

from __future__ import annotations

import argparse
import json
import sys

from .dice import DiceError, parse_spec, roll_many
from .histogram import render, summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dicestats",
        description="Roll NdS dice and print an ASCII histogram.",
    )
    parser.add_argument("spec", help="dice expression such as 3d6 or 2d8+1")
    parser.add_argument(
        "--rolls", type=int, default=1000, help="number of rolls (default 1000)"
    )
    parser.add_argument("--seed", type=int, default=None, help="seed for the roll generator")
    parser.add_argument(
        "--width", type=int, default=40, help="histogram bar width in characters (default 40)"
    )
    parser.add_argument("--json", action="store_true", help="print a JSON summary instead")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        spec = parse_spec(args.spec)
        totals = roll_many(spec, args.rolls, args.seed)
    except DiceError as exc:
        parser.error(str(exc))
        return 2
    if args.json:
        print(json.dumps(summary(spec, totals), indent=2, sort_keys=True))
    else:
        print(render(spec, totals, width=max(4, args.width)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
