"""Data-quality and lexicon-overlap checks."""

from __future__ import annotations

from collections import Counter, defaultdict

from .io_utils import parse_float


REQUIRED_COLUMNS = [
    "id",
    "split",
    "language",
    "label",
    "note",
    "account_age_days",
    "message_count",
    "has_external_link",
    "verified",
]


def schema_check(rows: list[dict[str, str]]) -> dict:
    """Check required columns, duplicate IDs, missing cells and labels."""
    columns = list(rows[0].keys()) if rows else []
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in columns]

    id_counts = Counter(row.get("id", "") for row in rows)
    duplicate_ids = sorted([item for item, count in id_counts.items() if item and count > 1])

    missing_by_column = {column: 0 for column in REQUIRED_COLUMNS}
    numeric_invalid: dict[str, int] = defaultdict(int)

    for row in rows:
        for column in REQUIRED_COLUMNS:
            if not str(row.get(column, "")).strip():
                missing_by_column[column] += 1

        for column in ("account_age_days", "message_count"):
            value = str(row.get(column, "")).strip()
            if value and parse_float(value) is None:
                numeric_invalid[column] += 1

    label_counts = Counter(row.get("label", "unknown") for row in rows)
    split_counts = Counter(row.get("split", "unknown") for row in rows)

    return {
        "row_count": len(rows),
        "columns": columns,
        "missing_columns": missing_columns,
        "duplicate_ids": duplicate_ids,
        "missing_by_column": missing_by_column,
        "numeric_invalid": dict(numeric_invalid),
        "label_counts": dict(sorted(label_counts.items())),
        "split_counts": dict(sorted(split_counts.items())),
    }


def lexicon_overlap(
    rows: list[dict[str, str]],
    terms: list[str],
    text_field: str = "note",
    label_field: str = "label",
    positive_label: str = "risk",
) -> dict:
    """Measure lexical overlap between positive notes and a term list.

    This is deliberately named overlap, not recall: the denominator is
    positive-labeled notes and matching is simple substring search. It does
    not evaluate model predictions.
    """
    positive_rows = [row for row in rows if row.get(label_field) == positive_label]
    matched_rows = []
    term_counts = Counter()

    for row in positive_rows:
        text = str(row.get(text_field, "")).lower()
        hits = [term for term in terms if term in text]
        if hits:
            matched_rows.append(row.get("id", ""))
            term_counts.update(hits)

    total = len(positive_rows)
    matched = len(matched_rows)

    return {
        "positive_rows": total,
        "matched_rows": matched,
        "overlap_rate": matched / total if total else 0.0,
        "matched_ids": matched_rows,
        "term_counts": dict(term_counts.most_common()),
        "interpretation": "词表与备注文本的重合比例，不是模型召回率、线上拦截率或处罚准确率。",
    }
