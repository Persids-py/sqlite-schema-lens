from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .diff import diff_schemas
from .inspector import inspect_database
from .renderers import render_diff, render_schema


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="schema-lens",
        description="Document and compare SQLite database schemas.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser("inspect", help="Inspect one SQLite database.")
    inspect_parser.add_argument("database", help="SQLite database file to inspect.")
    inspect_parser.add_argument(
        "--format",
        choices=("markdown", "json", "mermaid"),
        default="markdown",
        help="Output format. Default: markdown.",
    )
    inspect_parser.add_argument("--output", metavar="PATH", help="Write output to a file.")
    inspect_parser.add_argument(
        "--include-row-counts",
        action="store_true",
        help="Count rows for each table. This may be slower on large databases.",
    )

    diff_parser = subparsers.add_parser("diff", help="Compare two SQLite database schemas.")
    diff_parser.add_argument("left_database", help="Baseline SQLite database file.")
    diff_parser.add_argument("right_database", help="Database file to compare against the baseline.")
    diff_parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format. Default: markdown.",
    )
    diff_parser.add_argument("--output", metavar="PATH", help="Write output to a file.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "inspect":
            schema = inspect_database(args.database, include_row_counts=args.include_row_counts)
            output = render_schema(schema, args.format)
        else:
            left = inspect_database(args.left_database)
            right = inspect_database(args.right_database)
            schema_diff = diff_schemas(left, right)
            output = render_diff(schema_diff, args.format)
    except (FileNotFoundError, ValueError) as error:
        parser.exit(2, f"schema-lens: error: {error}\n")

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)

    return 0

