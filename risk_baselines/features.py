"""Deterministic binary features for the dependency-free baseline."""

from __future__ import annotations

from .io_utils import parse_bool, parse_float


FEATURE_NAMES = [
    "term_hit",
    "external_link",
    "high_volume",
    "new_account",
    "unverified",
    "missing_account_age",
    "missing_message_count",
]


def extract_features(row: dict[str, str], terms: list[str]) -> dict[str, int]:
    """Convert one CSV row into stable binary features."""
    text = str(row.get("note", "")).lower()
    account_age = parse_float(row.get("account_age_days"))
    message_count = parse_float(row.get("message_count"))

    return {
        "term_hit": int(any(term in text for term in terms)),
        "external_link": parse_bool(row.get("has_external_link")),
        "high_volume": int(message_count is not None and message_count >= 60),
        "new_account": int(account_age is not None and account_age <= 30),
        "unverified": 1 - parse_bool(row.get("verified")),
        "missing_account_age": int(account_age is None),
        "missing_message_count": int(message_count is None),
    }


def feature_vector(row: dict[str, str], terms: list[str]) -> list[int]:
    """Return features in the fixed FEATURE_NAMES order."""
    features = extract_features(row, terms)
    return [features[name] for name in FEATURE_NAMES]
