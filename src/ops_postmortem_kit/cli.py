"""CLI for ops-postmortem-kit."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import parse_log


def build_parser():
    p = argparse.ArgumentParser(
        prog="ops-postmortem-kit", description="Build postmortem reports from incident logs."
    )
    p.add_argument("input", nargs="?", default="-", help="log file, or - for stdin")
    p.add_argument("--title", default="Incident")
    p.add_argument("--output", "-o", type=Path, help="write Markdown report to this file")
    p.add_argument("--json", action="store_true", help="emit JSON stats instead of Markdown")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        )
        incident = parse_log(text, title=args.title)
        if args.json:
            print(json.dumps(incident.stats(), indent=2))
        elif args.output:
            args.output.write_text(incident.to_markdown(), encoding="utf-8")
            print(f"wrote postmortem with {len(incident.events)} events to {args.output}")
        else:
            print(incident.to_markdown(), end="")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
