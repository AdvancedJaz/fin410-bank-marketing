"""Rank UCI Bank Marketing contacts under a 20% call budget."""
import argparse
import json
from dataclasses import dataclass
from hashlib import sha256
from math import floor
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from download_data import DEFAULT_DATA, SOURCE_URL, verify_csv


SEED = 410
CALL_BUDGET = 0.20
RECALL_TARGET = 0.40

CATEGORICAL = (
    "job", "marital", "education", "default", "housing", "loan",
    "contact", "month", "day_of_week", "poutcome",
)
NUMERICAL = (
    "age", "prior_campaign_calls", "pdays", "previous", "emp.var.rate",
    "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed",
)
MODEL_LABELS = {
    "logistic_regression": "Logistic regression",
    "random_forest": "Random forest",
    "random_calling": "Random calling",
}


@dataclass(frozen=True)
class Candidate:
    model: str
    parameters: dict


def candidate_grid(mode: str) -> list[Candidate]:
    if mode == "quick":
        logistic_strengths = (0.1, 1.0)
        class_weights = (None,)
        forest_depths = (6, 12)
        leaves = (20,)
        trees = 40
    elif mode == "full":
        logistic_strengths = (0.01, 0.1, 1.0)
        class_weights = (None, "balanced")
        forest_depths = (6, 12, 20)
        leaves = (10, 50)
        trees = 120
    else:
        raise ValueError(f"Unknown run mode: {mode}")

    logistic = [
        Candidate("logistic_regression", {"C": strength, "class_weight": weight})
        for strength in logistic_strengths
        for weight in class_weights
    ]
    forests = [
        Candidate(
            "random_forest",
            {"max_depth": depth, "min_samples_leaf": leaf, "n_estimators": trees},
        )
        for depth in forest_depths
        for leaf in leaves
    ]
    return logistic + forests


def load_data(source: Path) -> pd.DataFrame:
    verify_csv(source.read_bytes())
    data = pd.read_csv(source, sep=";")
    return data


def make_features(data: pd.DataFrame) -> pd.DataFrame:
    features = data.assign(prior_campaign_calls=data["campaign"] - 1)
    return features.loc[:, [*CATEGORICAL, *NUMERICAL]]


def chronological_split(data: pd.DataFrame) -> dict[str, pd.DataFrame]:
    train_end = len(data) * 3 // 5
    validation_end = len(data) * 4 // 5
    return {
        "train": data.iloc[:train_end],
        "validation": data.iloc[train_end:validation_end],
        "test": data.iloc[validation_end:],
    }


def build_pipeline(candidate: Candidate) -> Pipeline:
    if candidate.model == "logistic_regression":
        estimator = LogisticRegression(
            solver="liblinear", max_iter=1_000, random_state=SEED, **candidate.parameters
        )
        numeric_transform = StandardScaler()
    elif candidate.model == "random_forest":
        estimator = RandomForestClassifier(
            random_state=SEED, n_jobs=1, **candidate.parameters
        )
        numeric_transform = "passthrough"
    else:
        raise ValueError(f"Unknown model: {candidate.model}")
    preprocess = ColumnTransformer(
        [
            ("categorical", OneHotEncoder(handle_unknown="ignore"), list(CATEGORICAL)),
            ("numeric", numeric_transform, list(NUMERICAL)),
        ],
        sparse_threshold=1.0,
    )
    return Pipeline([("preprocess", preprocess), ("estimator", estimator)])


def ranked_positions(scores: np.ndarray) -> np.ndarray:
    # Stable sort keeps the earlier CSV row first when scores are exactly equal.
    return np.argsort(-np.asarray(scores, dtype=float), kind="stable")


def budget_metrics(
    labels: np.ndarray, scores: np.ndarray, budget: float = CALL_BUDGET
) -> dict:
    labels = np.asarray(labels)
    scores = np.asarray(scores)
    if labels.ndim != 1 or labels.shape != scores.shape:
        raise ValueError("Labels and scores must be matching one-dimensional arrays.")
    if not 0 < budget <= 1:
        raise ValueError("The call-budget fraction must be in (0, 1].")
    if not np.isin(labels, [0, 1]).all() or not np.isfinite(scores).all():
        raise ValueError("Use binary labels and finite scores.")

    calls = floor(budget * len(labels))
    positives = int(labels.sum())
    captured = int(labels[ranked_positions(scores)[:calls]].sum())
    return {
        "calls": calls,
        "positives_captured": captured,
        "recall_at_20": captured / positives if positives else 0.0,
        "precision_at_20": captured / calls if calls else 0.0,
    }


def evaluate(labels: np.ndarray, scores: np.ndarray) -> dict:
    return {
        **budget_metrics(labels, scores),
        "auroc": float(roc_auc_score(labels, scores)),
        "average_precision": float(average_precision_score(labels, scores)),
    }


def random_baseline(labels: np.ndarray) -> dict:
    sample_size = len(labels)
    calls = floor(CALL_BUDGET * sample_size)
    prevalence = float(labels.mean())
    return {
        "calls": calls,
        "positives_captured": calls * prevalence,
        "recall_at_20": calls / sample_size,
        "precision_at_20": prevalence,
        "auroc": 0.5,
        "average_precision": prevalence,
    }


def save_figures(labels: np.ndarray, scores_by_model: dict, output: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    colors = {"logistic_regression": "#1F5986", "random_forest": "#A74731"}
    with plt.rc_context({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False}):
        figure, (gains_ax, pr_ax) = plt.subplots(1, 2, figsize=(11.5, 4.4), layout="constrained")
        row_count = len(labels)
        fractions = np.arange(row_count + 1) / row_count
        for model, scores in scores_by_model.items():
            ranked_labels = labels[ranked_positions(scores)]
            gains = np.r_[0, np.cumsum(ranked_labels) / labels.sum()]
            gains_ax.plot(fractions, gains, label=MODEL_LABELS[model], color=colors[model], lw=2)
            precision, recall, _ = precision_recall_curve(labels, scores)
            pr_ax.plot(recall, precision, label=MODEL_LABELS[model], color=colors[model], lw=2)

        gains_ax.plot([0, 1], [0, 1], ls="--", color="#66727D", label="Random calling")
        gains_ax.axvline(CALL_BUDGET, color="#66727D", linestyle=":", linewidth=1)
        gains_ax.scatter(CALL_BUDGET, RECALL_TARGET, marker="D", color="#202529", zorder=3,
                         label="40% recall target")
        pr_ax.axhline(labels.mean(), ls="--", color="#66727D", label="Test prevalence")
        gains_ax.set(title="Cumulative gains", xlabel="Share of contacts called",
                     ylabel="Share of subscribers reached")
        pr_ax.set(title="Precision–recall", xlabel="Recall", ylabel="Precision")
        for axes in (gains_ax, pr_ax):
            axes.set(xlim=(0, 1), ylim=(0, 1.02))
            axes.xaxis.set_major_formatter(PercentFormatter(xmax=1))
            axes.yaxis.set_major_formatter(PercentFormatter(xmax=1))
            axes.legend(loc="best", frameon=False)
        figure.savefig(output / "test_curves.png", dpi=200)
        plt.close(figure)


def run_experiment(source: Path, output: Path, mode: str = "full") -> dict:
    data = load_data(source)
    splits = chronological_split(data)
    x_train = make_features(splits["train"])
    y_train = splits["train"]["y"].eq("yes").to_numpy(dtype=int)
    x_validation = make_features(splits["validation"])
    y_validation = splits["validation"]["y"].eq("yes").to_numpy(dtype=int)

    trials = []
    best_by_model = {}
    for candidate in candidate_grid(mode):
        fitted = build_pipeline(candidate).fit(x_train, y_train)
        scores = fitted.predict_proba(x_validation)[:, 1]
        metrics = evaluate(y_validation, scores)
        trials.append({"model": candidate.model, "parameters": candidate.parameters, **metrics})
        previous = best_by_model.get(candidate.model)
        if previous is None or metrics["recall_at_20"] > previous[1]["recall_at_20"]:
            best_by_model[candidate.model] = (candidate, metrics)

    # dict order follows candidate_grid, so equal validation recall favors logistic regression.
    selected_model = max(best_by_model, key=lambda model: best_by_model[model][1]["recall_at_20"])

    development = pd.concat([splits["train"], splits["validation"]])
    x_development = make_features(development)
    y_development = development["y"].eq("yes").to_numpy(dtype=int)
    x_test = make_features(splits["test"])
    y_test = splits["test"]["y"].eq("yes").to_numpy(dtype=int)

    comparison = [
        {"split": "validation", "model": "random_calling", **random_baseline(y_validation)},
        {"split": "test", "model": "random_calling", **random_baseline(y_test)},
    ]
    scores_by_model = {}
    for name, (candidate, validation) in best_by_model.items():
        final = build_pipeline(candidate).fit(x_development, y_development)
        scores = final.predict_proba(x_test)[:, 1]
        scores_by_model[name] = scores
        comparison.extend([
            {"split": "validation", "model": name, **validation},
            {"split": "test", "model": name, **evaluate(y_test, scores)},
        ])

    split_summary = {}
    for name, part in splits.items():
        positives = int(part["y"].eq("yes").sum())
        split_summary[name] = {
            "rows": len(part),
            "row_start_inclusive": int(part.index[0]),
            "row_end_exclusive": int(part.index[-1]) + 1,
            "positives": positives,
            "prevalence": positives / len(part),
        }
    results = {
        "mode": mode,
        "seed": SEED,
        "data_url": SOURCE_URL,
        "data_sha256": sha256(source.read_bytes()).hexdigest(),
        "call_budget_fraction": CALL_BUDGET,
        "recall_target": RECALL_TARGET,
        "split_summary": split_summary,
        "selected_model_from_validation": selected_model,
        "selected_parameters_by_model": {
            name: candidate.parameters for name, (candidate, _) in best_by_model.items()
        },
        "metrics": comparison,
    }

    output.mkdir(parents=True, exist_ok=True)
    (output / "metrics.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    pd.DataFrame(comparison).to_csv(output / "metrics.csv", index=False)
    trial_table = pd.DataFrame(trials)
    trial_table["parameters"] = trial_table["parameters"].map(json.dumps)
    trial_table.to_csv(output / "validation_grid.csv", index=False)
    save_figures(y_test, scores_by_model, output)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--mode", choices=("quick", "full"), default="full")
    args = parser.parse_args()
    output = args.output or Path("outputs" if args.mode == "full" else "quick_outputs")
    results = run_experiment(args.data, output, args.mode)
    print(f"Selected on validation: {MODEL_LABELS[results['selected_model_from_validation']]}")
    test_rows = [row for row in results["metrics"] if row["split"] == "test"]
    print(pd.DataFrame(test_rows).drop(columns="split").to_string(index=False, float_format="{:.4f}".format))
    print(f"Results saved to {output}/")
