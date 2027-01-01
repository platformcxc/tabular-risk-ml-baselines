"""Command-line entry point."""

from __future__ import annotations

import argparse
from pathlib import Path

from .io_utils import load_csv, load_terms
from .report import build_report


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate a synthetic risk baseline report.")
    parser.add_argument("--data", required=True, help="Path to synthetic CSV data.")
    parser.add_argument("--terms", required=True, help="Path to synthetic term list.")
    parser.add_argument("--output", required=True, help="Path to output Markdown report.")
    args = parser.parse_args(argv)

    rows = load_csv(args.data)
    terms = load_terms(args.terms)
    report = build_report(rows, terms)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    print(f"Report written to {output_path}")


if __name__ == "__main__":
    main()
