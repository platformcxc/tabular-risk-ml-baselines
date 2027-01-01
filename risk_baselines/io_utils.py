"""Input loading helpers."""

from __future__ import annotations

import csv
from pathlib import Path


def load_csv(path: str | Path) -> list[dict[str, str]]:
    """Load a CSV file using UTF-8 BOM-tolerant decoding."""
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_terms(path: str | Path) -> list[str]:
    """Load non-empty, non-comment terms from a text file."""
    terms = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            term = line.strip()
            if term and not term.startswith("#"):
                terms.append(term.lower())
    return sorted(set(terms))


def parse_float(value: object, default: float | None = None) -> float | None:
    """Parse a numeric cell, returning default for empty/invalid values."""
    if value is None:
        return default
    text = str(value).strip()
    if not text:
        return default
    try:
        return float(text)
    except ValueError:
        return default


def parse_bool(value: object) -> int:
    """Parse common boolean CSV encodings into 0/1."""
    return 1 if str(value or "").strip().lower() in {"1", "true", "yes", "y", "是"} else 0
