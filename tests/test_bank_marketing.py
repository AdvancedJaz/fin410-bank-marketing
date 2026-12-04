import unittest

import numpy as np
import pandas as pd

from bank_marketing import (
    CATEGORICAL,
    NUMERICAL,
    budget_metrics,
    build_pipeline,
    candidate_grid,
    chronological_split,
    make_features,
    random_baseline,
)


class RankingTests(unittest.TestCase):
    def test_exact_ties_follow_source_order_and_stay_within_budget(self):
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
        result = budget_metrics(np.array([0, 1]), np.array([0.1, 0.8]))
        self.assertEqual(result["calls"], 0)
        self.assertEqual(result["precision_at_20"], 0.0)
        self.assertEqual(result["recall_at_20"], 0.0)

    def test_random_baseline_uses_the_same_floor_and_prevalence(self):
        baseline = random_baseline(np.array([0, 1, 0, 0, 1, 0]))
        self.assertEqual(baseline["calls"], 1)
        self.assertAlmostEqual(baseline["recall_at_20"], 1 / 6)
        self.assertAlmostEqual(baseline["precision_at_20"], 1 / 3)


class PipelineTests(unittest.TestCase):
    def test_split_keeps_all_rows_disjoint_and_in_chronological_order(self):
        data = pd.DataFrame({"record": range(11)})
        splits = chronological_split(data)
        self.assertEqual([len(part) for part in splits.values()], [6, 2, 3])
        pd.testing.assert_frame_equal(pd.concat(splits.values()), data)
        self.assertFalse(pd.concat(splits.values()).index.has_duplicates)

    def test_features_exclude_duration_and_reconstruct_prior_attempts(self):
        rows = {column: ["unknown", "unknown"] for column in CATEGORICAL}
        rows.update({column: [0, 0] for column in NUMERICAL if column != "prior_campaign_calls"})
        rows.update({"campaign": [1, 4], "duration": [25, 1_200], "y": ["no", "yes"]})
        features = make_features(pd.DataFrame(rows))
        self.assertEqual(list(features.columns), [*CATEGORICAL, *NUMERICAL])
        self.assertEqual(features["prior_campaign_calls"].tolist(), [0, 3])

    def test_unseen_categories_score_and_scaler_uses_only_training_rows(self):
        train = pd.DataFrame(
            {**{column: ["unknown", "known"] for column in CATEGORICAL},
             **{column: [1, 3] for column in NUMERICAL}}
        )
        validation = pd.DataFrame(
            {**{column: ["unseen"] for column in CATEGORICAL},
             **{column: [1_000] for column in NUMERICAL}}
        )
        pipeline = build_pipeline(candidate_grid("quick")[0]).fit(train, [0, 1])
        scores = pipeline.predict_proba(validation)
        self.assertTrue(np.isfinite(scores).all())
        preprocess = pipeline.named_steps["preprocess"]
        np.testing.assert_array_equal(preprocess.named_transformers_["numeric"].mean_, 2)
        self.assertEqual(
            preprocess.named_transformers_["categorical"].categories_[0].tolist(),
            ["known", "unknown"],
        )


if __name__ == "__main__":
    unittest.main()
