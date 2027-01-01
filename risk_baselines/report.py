"""Markdown report generation."""

from __future__ import annotations

from .features import extract_features, feature_vector
from .models import (
    BernoulliNaiveBayes,
    confusion_counts,
    metrics_from_counts,
    rule_predict,
)
from .quality import lexicon_overlap, schema_check


def _pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def _metric_row(name: str, support: int, counts: dict[str, int], metrics: dict[str, float]) -> str:
    return (
        f"| {name} | {support} | {counts['tp']} | {counts['fp']} | {counts['tn']} | "
        f"{counts['fn']} | {_pct(metrics['precision'])} | {_pct(metrics['recall'])} | "
        f"{_pct(metrics['f1'])} | {_pct(metrics['fpr'])} | {_pct(metrics['accuracy'])} |"
    )


def build_report(rows: list[dict[str, str]], terms: list[str]) -> str:
    """Build a data-quality and baseline comparison report."""
    quality = schema_check(rows)
    overlap = lexicon_overlap(rows, terms)

    train_rows = [row for row in rows if row.get("split") == "train"]
    test_rows = [row for row in rows if row.get("split") == "test"]

    x_train = [feature_vector(row, terms) for row in train_rows]
    y_train = [row.get("label", "") for row in train_rows]
    x_test = [feature_vector(row, terms) for row in test_rows]
    y_test = [row.get("label", "") for row in test_rows]

    rule_predictions = [rule_predict(extract_features(row, terms)) for row in test_rows]

    nb = BernoulliNaiveBayes().fit(x_train, y_train)
    nb_predictions = nb.predict(x_test)

    rule_counts = confusion_counts(y_test, rule_predictions)
    nb_counts = confusion_counts(y_test, nb_predictions)
    rule_metrics = metrics_from_counts(rule_counts)
    nb_metrics = metrics_from_counts(nb_counts)

    lines = [
        "# Synthetic Risk Baseline Report",
        "",
        "## Data Quality",
        "",
        f"- Rows: **{quality['row_count']}**",
        f"- Missing required columns: {quality['missing_columns'] or 'none'}",
        f"- Duplicate IDs: {quality['duplicate_ids'] or 'none'}",
        f"- Invalid numeric cells: {quality['numeric_invalid'] or 'none'}",
        f"- Label distribution: `{quality['label_counts']}`",
        f"- Split distribution: `{quality['split_counts']}`",
        "",
        "Missing cells by column:",
        "",
        "| Column | Missing |",
        "| --- | ---: |",
    ]

    for column, count in quality["missing_by_column"].items():
        lines.append(f"| {column} | {count} |")

    term_counts = overlap["term_counts"]
    term_summary = ", ".join(f"`{term}`×{count}" for term, count in term_counts.items()) or "none"

    lines.extend(
        [
            "",
            "## Lexicon Overlap Audit",
            "",
            f"- Positive-labeled rows: **{overlap['positive_rows']}**",
            f"- Rows with at least one synthetic term hit: **{overlap['matched_rows']}**",
            f"- Note-text overlap rate: **{_pct(overlap['overlap_rate'])}**",
            f"- Term hits: {term_summary}",
            "",
            f"> {overlap['interpretation']}",
            "",
            "## Baseline Comparison",
            "",
            "| Model | Support | TP | FP | TN | FN | Precision | Recall | F1 | FPR | Accuracy |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            _metric_row("Explainable rule", len(y_test), rule_counts, rule_metrics),
            _metric_row("Bernoulli NB", len(y_test), nb_counts, nb_metrics),
            "",
            "## Boundaries",
            "",
            "- All records and terms are synthetic and only demonstrate the workflow.",
            "- The rule threshold and NB model are toy baselines, not production policy or model performance claims.",
            "- Lexicon overlap is computed against notes and must not be reported as model recall.",
            "- Real use requires time-based validation, label-definition checks, threshold tuning, and leakage analysis.",
            "",
        ]
    )

    return "\n".join(lines)
