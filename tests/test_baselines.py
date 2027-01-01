import unittest

from risk_baselines.features import FEATURE_NAMES
from risk_baselines.models import (
    BernoulliNaiveBayes,
    confusion_counts,
    metrics_from_counts,
    rule_predict,
)
from risk_baselines.quality import lexicon_overlap, schema_check


class QualityTest(unittest.TestCase):
    def test_schema_detects_duplicate_id_and_missing_column(self):
        rows = [
            {"id": "1", "split": "train", "label": "risk"},
            {"id": "1", "split": "test", "label": "benign"},
        ]
        result = schema_check(rows)
        self.assertEqual(result["duplicate_ids"], ["1"])
        self.assertIn("language", result["missing_columns"])

    def test_lexicon_overlap_is_not_called_recall(self):
        rows = [
            {"id": "1", "label": "risk", "note": "contains promo-link"},
            {"id": "2", "label": "risk", "note": "no term"},
        ]
        result = lexicon_overlap(rows, ["promo-link"])
        self.assertEqual(result["positive_rows"], 2)
        self.assertEqual(result["matched_rows"], 1)
        self.assertEqual(result["overlap_rate"], 0.5)
        self.assertIn("不是模型召回率", result["interpretation"])


class ModelTest(unittest.TestCase):
    def test_rule_model(self):
        risk_features = {name: 0 for name in FEATURE_NAMES}
        risk_features.update(term_hit=1, external_link=1, unverified=1)
        benign_features = {name: 0 for name in FEATURE_NAMES}

        self.assertEqual(rule_predict(risk_features), "risk")
        self.assertEqual(rule_predict(benign_features), "benign")

    def test_naive_bayes_and_metrics(self):
        x = [
            [1, 1, 1, 1, 1, 0, 0],
            [1, 1, 1, 0, 1, 0, 0],
            [0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 0, 0, 0],
        ]
        y = ["risk", "risk", "benign", "benign"]
        model = BernoulliNaiveBayes().fit(x, y)
        predictions = model.predict(x)

        counts = confusion_counts(y, predictions)
        metrics = metrics_from_counts(counts)

        self.assertEqual(predictions, y)
        self.assertEqual(counts["tp"], 2)
        self.assertEqual(counts["tn"], 2)
        self.assertEqual(metrics["accuracy"], 1.0)


if __name__ == "__main__":
    unittest.main()
