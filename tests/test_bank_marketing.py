import unittest

import numpy as np
import pandas as pd

from bank_marketing import run_notebook_cells


class NotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.definitions = {}
        run_notebook_cells(cls.definitions, definitions_only=True)

    def test_exact_ties_follow_source_order_and_stay_within_budget(self):
        budget_metrics = self.definitions["budget_metrics"]
        labels = np.array([0, 1, 1, 0, 0, 1])
        scores = np.array([0.8, 0.8, 0.1, 0.0, 0.0, 0.0])
        result = budget_metrics(labels, scores)
        self.assertEqual(result["calls"], 1)
        self.assertEqual(result["positives_captured"], 0)
        np.testing.assert_allclose(
            list(budget_metrics(labels, scores, 0.5).values()),
            [3, 2, 2 / 3, 2 / 3],
        )

    def test_zero_calls_for_small_batches(self):
        budget_metrics = self.definitions["budget_metrics"]
        result = budget_metrics(np.array([0, 1]), np.array([0.1, 0.8]))
        self.assertEqual(result["calls"], 0)
        self.assertEqual(result["precision_at_20"], 0.0)
        self.assertEqual(result["recall_at_20"], 0.0)

    def test_random_baseline_uses_the_same_floor_and_prevalence(self):
        random_baseline = self.definitions["random_baseline"]
        baseline = random_baseline(np.array([0, 1, 0, 0, 1, 0]))
        self.assertEqual(baseline["calls"], 1)
        self.assertAlmostEqual(baseline["recall_at_20"], 1 / 6)
        self.assertAlmostEqual(baseline["precision_at_20"], 1 / 3)

    def test_features_exclude_duration_and_reconstruct_prior_attempts(self):
        make_features = self.definitions["make_features"]
        macro_calendar = self.definitions["macro_calendar"]
        rows = {column: [0, 0] for column in macro_calendar}
        rows.update({"campaign": [1, 4], "duration": [25, 1_200], "y": ["no", "yes"]})
        data = pd.DataFrame(rows)
        features = make_features(data, "full")
        self.assertEqual(list(features.columns), macro_calendar + ["prior_campaign_calls"])
        self.assertEqual(features["prior_campaign_calls"].tolist(), [0, 3])
        self.assertEqual(list(make_features(data, "no_macro_calendar")), ["prior_campaign_calls"])

    def test_unseen_categories_do_not_change_scoring_columns(self):
        prepare_features = self.definitions["prepare_features"]
        train = pd.DataFrame({"contact": ["telephone", "cellular"], "age": [1, 3]})
        validation = pd.DataFrame({"contact": ["unseen"], "age": [1_000]})
        encoded_train, encoded_validation = prepare_features(train, validation, scale=False)
        self.assertEqual(encoded_train.columns.tolist(), encoded_validation.columns.tolist())
        self.assertEqual(encoded_validation[["contact_cellular", "contact_telephone"]].sum().sum(), 0)

        scaled_train, scaled_validation = prepare_features(train, validation, scale=True)
        np.testing.assert_array_equal(scaled_train[:, 0], [-1, 1])
        np.testing.assert_array_equal(scaled_validation[:, 0], [998])


if __name__ == "__main__":
    unittest.main()
