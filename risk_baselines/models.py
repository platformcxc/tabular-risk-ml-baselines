"""Simple baseline models and metric helpers."""

from __future__ import annotations

from math import exp, log

from .features import FEATURE_NAMES


def safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def confusion_counts(gold: list[str], predicted: list[str], positive: str = "risk") -> dict[str, int]:
    counts = {"tp": 0, "fp": 0, "tn": 0, "fn": 0}
    for y_true, y_pred in zip(gold, predicted):
        if y_true == positive and y_pred == positive:
            counts["tp"] += 1
        elif y_true != positive and y_pred == positive:
            counts["fp"] += 1
        elif y_true != positive and y_pred != positive:
            counts["tn"] += 1
        elif y_true == positive and y_pred != positive:
            counts["fn"] += 1
    return counts


def metrics_from_counts(counts: dict[str, int]) -> dict[str, float]:
    tp, fp, tn, fn = (counts[key] for key in ("tp", "fp", "tn", "fn"))
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall)
    fpr = safe_div(fp, fp + tn)
    accuracy = safe_div(tp + tn, tp + fp + tn + fn)
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": fpr,
        "accuracy": accuracy,
    }


def rule_predict(features: dict[str, int]) -> str:
    """Explainable demonstration rule, not a production policy."""
    score = 0
    score += 2 * features["term_hit"]
    score += 2 * features["external_link"]
    score += features["high_volume"]
    score += features["new_account"]
    score += features["unverified"]
    return "risk" if score >= 4 else "benign"


class BernoulliNaiveBayes:
    """A small Bernoulli NB implementation for binary features."""

    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.classes: list[str] = []
        self.class_log_prior: dict[str, float] = {}
        self.feature_log_prob: dict[str, list[float]] = {}

    def fit(self, vectors: list[list[int]], labels: list[str]) -> "BernoulliNaiveBayes":
        self.classes = sorted(set(labels))
        total = len(labels)

        for label in self.classes:
            class_vectors = [vector for vector, y in zip(vectors, labels) if y == label]
            class_count = len(class_vectors)
            self.class_log_prior[label] = log(class_count / total)

            probabilities = []
            for feature_index in range(len(FEATURE_NAMES)):
                positive_count = sum(vector[feature_index] for vector in class_vectors)
                probability = (positive_count + self.alpha) / (class_count + 2 * self.alpha)
                probabilities.append(log(probability))
            self.feature_log_prob[label] = probabilities

        return self

    def predict_one(self, vector: list[int]) -> str:
        best_label = None
        best_score = float("-inf")

        for label in self.classes:
            score = self.class_log_prior[label]
            for feature_index, value in enumerate(vector):
                log_p = self.feature_log_prob[label][feature_index]
                if value == 1:
                    score += log_p
                else:
                    score += log(1 - exp(log_p))

            if score > best_score:
                best_score = score
                best_label = label

        return best_label or "benign"

    def predict(self, vectors: list[list[int]]) -> list[str]:
        return [self.predict_one(vector) for vector in vectors]
