<<<<<<< HEAD
"""Model evaluation and error analysis stage for Phase 1 MLOps pipeline.

Evaluates trained baseline classifier exclusively on the held-out test split,
computes multi-class classification metrics with explicit [0, 1, 2, 3] class ordering,
exports metrics.json and confusion matrix plot, and logs results to MLflow.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

# Ensure project root is in sys.path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import joblib
import matplotlib
import mlflow
import numpy as np
import pandas as pd
=======
#!/usr/bin/env python3
"""
Evaluate both models on test data, apply selection rule, and log results.
"""

import json
import logging
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import yaml
>>>>>>> teammate/main
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
<<<<<<< HEAD
)

from src.features.build_features import transform_features
from src.models.train_baseline import setup_mlflow_tracking
from src.utils.config import compute_data_fingerprint, get_logger, load_params

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

logger = get_logger("src.evaluation.evaluate")

ALL_CLASSES = [0, 1, 2, 3]
CLASS_LABELS = {
    0: "Poor",
    1: "Needs Improvement",
    2: "Good",
    3: "Excellent",
}


def compute_evaluation_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    classes: list[Any] | None = None,
) -> dict[str, Any]:
    """Calculates multi-class classification metrics with explicit class ordering.

    Args:
        y_true: Ground truth target labels.
        y_pred: Model predicted target labels.
        classes: Ordered list of all class IDs or names.

    Returns:
        Dictionary of computed metrics, per-class metrics, and confusion matrix.
    """
    if classes is not None:
        target_classes = classes
    elif len(y_true) > 0 and isinstance(y_true[0], str):
        target_classes = sorted(set(y_true) | set(y_pred))
    else:
        target_classes = ALL_CLASSES

    acc = float(accuracy_score(y_true, y_pred))
    f1_w = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))
    f1_m = float(f1_score(y_true, y_pred, average="macro", zero_division=0))
    prec_w = float(precision_score(y_true, y_pred, average="weighted", zero_division=0))
    rec_w = float(recall_score(y_true, y_pred, average="weighted", zero_division=0))

    # Confusion matrix with explicit class labels
    cm = confusion_matrix(y_true, y_pred, labels=target_classes).tolist()

    # Per-class metrics
    per_class_f1 = f1_score(y_true, y_pred, average=None, labels=target_classes, zero_division=0)
    per_class_prec = precision_score(
        y_true, y_pred, average=None, labels=target_classes, zero_division=0
    )
    per_class_rec = recall_score(
        y_true, y_pred, average=None, labels=target_classes, zero_division=0
    )

    per_class_breakdown: dict[str, dict[str, Any]] = {}
    for idx, c in enumerate(target_classes):
        label_name = CLASS_LABELS.get(c, str(c))
        key = (
            f"class_{c}_{label_name}"
            if isinstance(c, (int, np.integer)) and c in CLASS_LABELS
            else str(c)
        )
        per_class_breakdown[key] = {
            "f1": float(per_class_f1[idx]),
            "precision": float(per_class_prec[idx]),
            "recall": float(per_class_rec[idx]),
            "support": int(np.sum(y_true == c)),
        }

    return {
        "accuracy": round(acc, 4),
        "f1_weighted": round(f1_w, 4),
        "f1_macro": round(f1_m, 4),
        "precision_weighted": round(prec_w, 4),
        "recall_weighted": round(rec_w, 4),
        "confusion_matrix": cm,
        "classes": [int(c) if isinstance(c, (int, np.integer)) else str(c) for c in target_classes],
        "per_class": per_class_breakdown,
    }


def plot_confusion_matrix(
    cm: list[list[int]],
    output_path: str | Path,
    classes: list[Any] | None = None,
) -> Path:
    """Generates and saves a confusion matrix visualization using matplotlib.

    Args:
        cm: Confusion matrix 2D list.
        output_path: Path to output PNG image.
        classes: Ordered list of class IDs or names.

    Returns:
        Path to the saved PNG image.
    """
    target_classes = classes or ALL_CLASSES
    labels = [
        (
            f"{c}: {CLASS_LABELS.get(c, '')}"
            if isinstance(c, (int, np.integer)) and c in CLASS_LABELS
            else str(c)
        )
        for c in target_classes
    ]
    matrix = np.array(cm)

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(matrix, interpolation="nearest", cmap=plt.cm.Oranges)
    fig.colorbar(im, ax=ax)

    ax.set(
        xticks=np.arange(len(labels)),
        yticks=np.arange(len(labels)),
        xticklabels=labels,
        yticklabels=labels,
        ylabel="True Label",
        xlabel="Predicted Label",
        title="Confusion Matrix (Baseline Classifier)",
    )

    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")

    # Annotate counts inside cells
    thresh = matrix.max() / 2.0 if matrix.max() > 0 else 1.0
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(
                j,
                i,
                format(matrix[i, j], "d"),
                ha="center",
                va="center",
                color="white" if matrix[i, j] > thresh else "black",
            )

    fig.tight_layout()
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_file, dpi=150)
    plt.close(fig)

    logger.info(f"Saved confusion matrix figure to '{out_file}'.")
    return out_file


def extract_misclassified_examples(
    df: pd.DataFrame,
    y_true: np.ndarray,
    y_pred: np.ndarray,
    max_examples: int = 5,
) -> list[dict[str, Any]]:
    """Extracts misclassified instances with PII and sensitive info excluded.

    Args:
        df: Test DataFrame.
        y_true: Ground truth array.
        y_pred: Predicted array.
        max_examples: Maximum misclassified samples to collect.

    Returns:
        List of sanitized error records.
    """
    errors: list[dict[str, Any]] = []
    mis_idx = np.where(y_true != y_pred)[0]

    for idx in mis_idx[:max_examples]:
        row = df.iloc[idx]
        true_val = (
            int(y_true[idx]) if isinstance(y_true[idx], (int, np.integer)) else str(y_true[idx])
        )
        pred_val = (
            int(y_pred[idx]) if isinstance(y_pred[idx], (int, np.integer)) else str(y_pred[idx])
        )
        errors.append(
            {
                "question_id": str(row.get("question_id", "UNKNOWN")),
                "domain": str(row.get("domain", "UNKNOWN")),
                "difficulty": str(row.get("difficulty", "UNKNOWN")),
                "true_label": true_val,
                "predicted_label": pred_val,
                "question_preview": str(row.get("question", ""))[:80],
                "candidate_answer_preview": str(row.get("candidate_answer", ""))[:80],
            }
        )

    return errors


def _verify_input_paths(paths: list[tuple[Path, str]]) -> None:
    """Verifies that all required file paths exist."""
    for path, desc in paths:
        if not path.is_file():
            raise FileNotFoundError(
                f"{desc} not found at '{path.resolve()}'. Please complete upstream pipeline stages first."
            )


def _resolve_target_classes(
    clf: Any, target_col: str, y_true: np.ndarray, y_pred: np.ndarray
) -> list[Any]:
    """Determines class list ordering for evaluation metrics."""
    target_classes = getattr(clf, "classes_", None)
    if target_classes is not None:
        return list(target_classes)
    if target_col == "quality_label":
        return ALL_CLASSES
    return sorted(set(y_true) | set(y_pred))


def evaluate_model(
    test_path: str | Path,
    model_path: str | Path,
    vectorizer_path: str | Path,
    metrics_output_path: str | Path = "reports/metrics.json",
    figure_output_path: str | Path = "reports/figures/confusion_matrix.png",
    track_with_mlflow: bool = True,
    target_column: str | None = None,
) -> dict[str, Any]:
    """Loads test split and model, evaluates predictions, writes reports, and logs to MLflow.

    Args:
        test_path: Path to processed test.parquet.
        model_path: Path to models/baseline_model.joblib.
        vectorizer_path: Path to models/tfidf_vectorizer.joblib.
        metrics_output_path: Path to save reports/metrics.json.
        figure_output_path: Path to save confusion matrix image.
        track_with_mlflow: Whether to log evaluation metrics to MLflow.
        target_column: Target column name ('domain' or 'quality_label').

    Returns:
        Dictionary of evaluation results.

    Raises:
        FileNotFoundError: If any required input artifact does not exist.
        ValueError: If test set is empty or missing target column.
    """
    test_file = Path(test_path)
    mod_file = Path(model_path)
    vec_file = Path(vectorizer_path)
    metrics_file = Path(metrics_output_path)
    fig_file = Path(figure_output_path)

    _verify_input_paths(
        [
            (test_file, "Test dataset"),
            (mod_file, "Trained model artifact"),
            (vec_file, "Fitted vectorizer artifact"),
        ]
    )

    logger.info(f"Loading held-out test data from '{test_file}'...")
    test_df = pd.read_parquet(test_file)
    if test_df.empty:
        raise ValueError("Test DataFrame is empty (0 samples).")

    target_col = target_column or ("domain" if "domain" in test_df.columns else "quality_label")
    if target_col not in test_df.columns:
        raise ValueError(f"Test DataFrame missing '{target_col}' column.")

    y_true = test_df[target_col].to_numpy()
    fingerprint = compute_data_fingerprint(test_df)

    logger.info(f"Loading vectorizer from '{vec_file}'...")
    vectorizer = joblib.load(vec_file)

    logger.info(f"Loading model bundle from '{mod_file}'...")
    bundle = joblib.load(mod_file)
    clf = bundle["model"] if isinstance(bundle, dict) and "model" in bundle else bundle

    logger.info(f"Transforming {len(test_df)} test samples...")
    x_test, _ = transform_features(test_df, vectorizer, target_column=target_col)

    logger.info("Computing predictions on test set...")
    y_pred = clf.predict(x_test)

    classes_list = _resolve_target_classes(clf, target_col, y_true, y_pred)

    # Compute evaluation metrics
    results = compute_evaluation_metrics(y_true, y_pred, classes=classes_list)
    results["target_column"] = target_col
    results["n_test_samples"] = int(len(test_df))
    results["test_data_fingerprint"] = fingerprint
    results["misclassified_examples"] = extract_misclassified_examples(test_df, y_true, y_pred)

    # Export metrics.json
    metrics_file.parent.mkdir(parents=True, exist_ok=True)
    with metrics_file.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    logger.info(f"Saved evaluation metrics to '{metrics_file}'.")

    # Plot confusion matrix
    plot_confusion_matrix(results["confusion_matrix"], fig_file, classes=classes_list)

    # MLflow Tracking
    if track_with_mlflow:
        setup_mlflow_tracking()
        with mlflow.start_run(run_name="baseline_evaluation"):
            mlflow.log_metric("accuracy", results["accuracy"])
            mlflow.log_metric("f1_weighted", results["f1_weighted"])
            mlflow.log_metric("f1_macro", results["f1_macro"])
            mlflow.log_metric("precision_weighted", results["precision_weighted"])
            mlflow.log_metric("recall_weighted", results["recall_weighted"])
            mlflow.log_param("test_samples", results["n_test_samples"])
            mlflow.log_param("test_data_fingerprint", fingerprint[:16])

            if fig_file.is_file():
                try:
                    mlflow.log_artifact(str(fig_file), artifact_path="evaluation")
                except Exception as exc:
                    logger.warning(f"Could not log confusion matrix artifact to MLflow: {exc}")

            if metrics_file.is_file():
                try:
                    mlflow.log_artifact(str(metrics_file), artifact_path="evaluation")
                except Exception as exc:
                    logger.warning(f"Could not log metrics.json to MLflow: {exc}")

            logger.info("Successfully logged test evaluation metrics to MLflow.")

    return results


def main() -> None:
    """CLI entrypoint for DVC evaluate stage."""
    parser = argparse.ArgumentParser(description="Evaluate baseline model on test data.")
    parser.add_argument(
        "--test-data",
        type=str,
        default="data/processed/test.parquet",
        help="Path to test Parquet split.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="models/baseline_model.joblib",
        help="Path to trained model artifact.",
    )
    parser.add_argument(
        "--vectorizer",
        type=str,
        default="models/tfidf_vectorizer.joblib",
        help="Path to fitted TF-IDF vectorizer artifact.",
    )
    parser.add_argument(
        "--metrics-output",
        type=str,
        default="reports/metrics.json",
        help="Path to save evaluation metrics JSON.",
    )
    parser.add_argument(
        "--figure-output",
        type=str,
        default="reports/figures/confusion_matrix.png",
        help="Path to save confusion matrix PNG.",
    )
    args = parser.parse_args()

    params = load_params()
    target_column = params.get("data", {}).get("target_column")

    evaluate_model(
        test_path=args.test_data,
        model_path=args.model,
        vectorizer_path=args.vectorizer,
        metrics_output_path=args.metrics_output,
        figure_output_path=args.figure_output,
        track_with_mlflow=True,
        target_column=target_column,
    )


if __name__ == "__main__":
    main()
=======
    precision_recall_fscore_support,
)

from src.features.build_features import (
    transform_data,
    TextLengthFeatures,
    ReferenceSimilarityFeatures,
)

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s",
)
logger = logging.getLogger(__name__)


def load_params(params_path: Path) -> dict:
    with open(params_path, "r") as f:
        return yaml.safe_load(f)


def load_config(config_path: Path) -> dict:
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def get_latest_mlflow_metrics(run_name: str, tracking_uri: str, experiment_name: str) -> dict:
    """Fetch the latest run metrics for a given run name."""
    mlflow.set_tracking_uri(tracking_uri)
    client = mlflow.tracking.MlflowClient()
    experiment = client.get_experiment_by_name(experiment_name)
    if experiment is None:
        raise ValueError(f"Experiment '{experiment_name}' not found")

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string=f"tags.mlflow.runName = '{run_name}'",
        order_by=["attributes.start_time DESC"],
        max_results=1,
    )
    if not runs:
        raise ValueError(f"No runs found for run_name='{run_name}'")

    run = runs[0]
    return {
        "run_id": run.info.run_id,
        "metrics": run.data.metrics,
        "params": run.data.params,
    }


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Compute all classification metrics."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision_weighted": float(precision_score(y_true, y_pred, average="weighted", zero_division=0)),
        "recall_weighted": float(recall_score(y_true, y_pred, average="weighted", zero_division=0)),
        "f1_weighted": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "f1_macro": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
    }


def compute_per_class_metrics(y_true: np.ndarray, y_pred: np.ndarray, target_classes: dict) -> dict:
    """Compute per-class precision, recall, F1 with support."""
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, average=None, zero_division=0, labels=[0, 1, 2, 3]
    )
    # target_classes uses integer keys in params.yaml
    return {
        target_classes[i]: {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }
        for i in range(4)
    }


def get_majority_baseline_metrics(y_train: np.ndarray, y_test: np.ndarray) -> dict:
    """Compute baseline metrics (always predict most frequent class from train)."""
    most_frequent = int(np.bincount(y_train).argmax())
    y_baseline = np.full_like(y_test, most_frequent)
    return {
        "most_frequent_class": most_frequent,
        "accuracy": float(accuracy_score(y_test, y_baseline)),
        "f1_macro": float(f1_score(y_test, y_baseline, average="macro", zero_division=0)),
    }


def apply_selection_rule(baseline_cv: dict, rf_cv: dict, baseline_val_f1_macro: float, rf_val_f1_macro: float) -> tuple:
    """
    Apply selection rule:
    - Choose higher grouped-CV f1_macro mean
    - If gap < max(CV f1_macro stds), tie-break by higher validation f1_macro
    Returns: (primary_model_name, reason)
    """
    baseline_mean = baseline_cv["cv_f1_macro_mean"]
    rf_mean = rf_cv["cv_f1_macro_mean"]
    baseline_std = baseline_cv["cv_f1_macro_std"]
    rf_std = rf_cv["cv_f1_macro_std"]

    gap = abs(baseline_mean - rf_mean)
    max_std = max(baseline_std, rf_std)

    logger.info(f"Baseline CV f1_macro: {baseline_mean:.4f} (±{baseline_std:.4f})")
    logger.info(f"RandomForest CV f1_macro: {rf_mean:.4f} (±{rf_std:.4f})")
    logger.info(f"Gap: {gap:.4f}, Max std: {max_std:.4f}")

    if gap < max_std:
        # Tie - use validation f1_macro
        if rf_val_f1_macro > baseline_val_f1_macro:
            return "random_forest", f"Tie on CV f1_macro (gap={gap:.4f} < max_std={max_std:.4f}); RandomForest has higher val f1_macro ({rf_val_f1_macro:.4f} vs {baseline_val_f1_macro:.4f})"
        else:
            return "logistic_regression", f"Tie on CV f1_macro (gap={gap:.4f} < max_std={max_std:.4f}); LogisticRegression has higher val f1_macro ({baseline_val_f1_macro:.4f} vs {rf_val_f1_macro:.4f})"
    else:
        # Clear winner on CV
        if rf_mean > baseline_mean:
            return "random_forest", f"RandomForest has higher CV f1_macro ({rf_mean:.4f} vs {baseline_mean:.4f})"
        else:
            return "logistic_regression", f"LogisticRegression has higher CV f1_macro ({baseline_mean:.4f} vs {rf_mean:.4f})"


def plot_confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray, class_names: list, title: str, save_path: Path):
    """Plot and save confusion matrix."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
                xticklabels=class_names, yticklabels=class_names)
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.title(title)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_class_distribution(train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame,
                            target_column: str, target_classes: dict, save_path: Path):
    """Plot class distribution across splits."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    splits = {
        "train": train_df[target_column].value_counts().sort_index(),
        "val": val_df[target_column].value_counts().sort_index(),
        "test": test_df[target_column].value_counts().sort_index(),
    }

    x = np.arange(4)
    width = 0.25
    fig, ax = plt.subplots(figsize=(10, 6))

    for i, (split_name, counts) in enumerate(splits.items()):
        values = [counts.get(j, 0) for j in range(4)]
        ax.bar(x + i * width, values, width, label=split_name.capitalize())

    ax.set_xlabel("Quality Label")
    ax.set_ylabel("Count")
    ax.set_title("Class Distribution Across Splits")
    ax.set_xticks(x + width)
    ax.set_xticklabels([target_classes[i] for i in range(4)])
    ax.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_answer_length_by_class(df: pd.DataFrame, target_column: str, target_classes: dict, save_path: Path):
    """Plot answer length (characters) by class."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import seaborn as sns

    df["answer_length"] = df["candidate_answer"].str.len()

    class_order = [target_classes[i] for i in range(4)]
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x=target_column, y="answer_length", order=range(4))
    plt.xticks(range(4), class_order)
    plt.xlabel("Quality Label")
    plt.ylabel("Answer Length (characters)")
    plt.title("Candidate Answer Length by Quality Class")
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    params = load_params(project_root / "params.yaml")
    config = load_config(project_root / "configs/config.yaml")

    # Paths
    processed_dir = project_root / params["data"]["processed_data_dir"]
    models_dir = project_root / config["paths"]["models_dir"]
    reports_dir = project_root / config["paths"]["reports_dir"]
    figures_dir = project_root / config["paths"]["figures_dir"]
    metrics_file = project_root / config["paths"]["metrics_file"]

    figures_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    # MLflow setup
    mlflow.set_tracking_uri(config["mlflow"]["tracking_uri"])
    mlflow.set_experiment(config["mlflow"]["experiment_name"])

    # Load test data
    logger.info("Loading test data...")
    test_df = pd.read_parquet(processed_dir / "test.parquet")
    X_test = test_df.drop(columns=[params["data"]["target_column"]])
    y_test = test_df[params["data"]["target_column"]].values

    # Also load train for majority baseline
    train_df = pd.read_parquet(processed_dir / "train.parquet")
    y_train = train_df[params["data"]["target_column"]].values
    val_df = pd.read_parquet(processed_dir / "val.parquet")

    # Load feature pipeline
    logger.info("Loading feature pipeline...")
    feature_pipeline = joblib.load(models_dir / "feature_pipeline.joblib")

    # Transform test data
    X_test_feat = transform_data(feature_pipeline, X_test)

    # Load both models
    logger.info("Loading models...")
    baseline_model = joblib.load(models_dir / "baseline_model.joblib")
    rf_model = joblib.load(models_dir / "rf_model.joblib")

    # Get CV and validation metrics from MLflow
    logger.info("Fetching MLflow metrics...")
    baseline_mlflow = get_latest_mlflow_metrics(
        "logistic_regression_baseline",
        config["mlflow"]["tracking_uri"],
        config["mlflow"]["experiment_name"],
    )
    rf_mlflow = get_latest_mlflow_metrics(
        "random_forest",
        config["mlflow"]["tracking_uri"],
        config["mlflow"]["experiment_name"],
    )

    # Extract metrics for selection
    baseline_cv = {
        "cv_f1_macro_mean": baseline_mlflow["metrics"]["cv_f1_macro_mean"],
        "cv_f1_macro_std": baseline_mlflow["metrics"]["cv_f1_macro_std"],
    }
    rf_cv = {
        "cv_f1_macro_mean": rf_mlflow["metrics"]["cv_f1_macro_mean"],
        "cv_f1_macro_std": rf_mlflow["metrics"]["cv_f1_macro_std"],
    }
    baseline_val_f1_macro = baseline_mlflow["metrics"]["val_f1_macro"]
    rf_val_f1_macro = rf_mlflow["metrics"]["val_f1_macro"]

    # Apply selection rule
    primary_model_name, selection_reason = apply_selection_rule(
        baseline_cv, rf_cv, baseline_val_f1_macro, rf_val_f1_macro
    )
    logger.info(f"Primary model: {primary_model_name} - {selection_reason}")

    # Evaluate both models on test
    models = {
        "logistic_regression": baseline_model,
        "random_forest": rf_model,
    }

    test_results = {}
    for name, model in models.items():
        y_pred = model.predict(X_test_feat)
        test_results[name] = {
            "metrics": compute_metrics(y_test, y_pred),
            "per_class": compute_per_class_metrics(y_test, y_pred, params["data"]["target_classes"]),
            "y_pred": y_pred,
        }

    # Majority baseline on test
    baseline_metrics = get_majority_baseline_metrics(y_train, y_test)

    # Test set info
    test_rows = len(test_df)
    test_questions = test_df["question_id"].nunique()

    # Prepare metrics.json
    metrics_json = {
        "test_evaluation": {
            "logistic_regression": {
                "test_metrics": test_results["logistic_regression"]["metrics"],
                "per_class_metrics": test_results["logistic_regression"]["per_class"],
            },
            "random_forest": {
                "test_metrics": test_results["random_forest"]["metrics"],
                "per_class_metrics": test_results["random_forest"]["per_class"],
            },
            "majority_class_baseline": baseline_metrics,
            "test_rows": test_rows,
            "test_unique_questions": test_questions,
        },
        "selection": {
            "cv_metrics": {
                "logistic_regression": baseline_cv,
                "random_forest": rf_cv,
            },
            "validation_f1_macro": {
                "logistic_regression": baseline_val_f1_macro,
                "random_forest": rf_val_f1_macro,
            },
            "primary_model": primary_model_name,
            "selection_reason": selection_reason,
            "selection_rule": params["evaluation"]["selection_rule"],
        },
        "notes": {
            "poor_class_test_rows": int(test_results["logistic_regression"]["per_class"]["Poor"]["support"]),
        },
    }

    # Save metrics.json
    with open(metrics_file, "w") as f:
        json.dump(metrics_json, f, indent=2)
    logger.info(f"Saved metrics to {metrics_file}")

    # Generate plots
    class_names = [params["data"]["target_classes"][i] for i in range(4)]

    # Confusion matrix for logistic_regression
    lr_cm_path = figures_dir / "confusion_matrix_logistic_regression.png"
    plot_confusion_matrix(
        y_test, test_results["logistic_regression"]["y_pred"], class_names,
        "Test Confusion Matrix - LogisticRegression", lr_cm_path
    )

    # Confusion matrix for random_forest
    rf_cm_path = figures_dir / "confusion_matrix_random_forest.png"
    plot_confusion_matrix(
        y_test, test_results["random_forest"]["y_pred"], class_names,
        "Test Confusion Matrix - RandomForest", rf_cm_path
    )

    # Primary model confusion matrix (copy for primary)
    primary_cm_path = figures_dir / "confusion_matrix.png"
    import shutil
    shutil.copy(
        lr_cm_path if primary_model_name == "logistic_regression" else rf_cm_path,
        primary_cm_path
    )

    # Class distribution plot
    dist_path = figures_dir / "class_distribution.png"
    plot_class_distribution(train_df, val_df, test_df, params["data"]["target_column"],
                            params["data"]["target_classes"], dist_path)

    # Answer length by class plot
    length_path = figures_dir / "answer_length_by_class.png"
    plot_answer_length_by_class(train_df, params["data"]["target_column"],
                                 params["data"]["target_classes"], length_path)

    # MLflow logging
    with mlflow.start_run(run_name="final_test_evaluation") as run:
        # Log test metrics for both models
        for name in ["logistic_regression", "random_forest"]:
            for k, v in test_results[name]["metrics"].items():
                mlflow.log_metric(f"test_{name}_{k}", v)

        # Log majority baseline
        for k, v in baseline_metrics.items():
            if k != "most_frequent_class":
                mlflow.log_metric(f"test_baseline_{k}", v)

        # Log CV and validation metrics used for selection
        mlflow.log_metric("cv_f1_macro_mean_baseline", baseline_cv["cv_f1_macro_mean"])
        mlflow.log_metric("cv_f1_macro_std_baseline", baseline_cv["cv_f1_macro_std"])
        mlflow.log_metric("cv_f1_macro_mean_rf", rf_cv["cv_f1_macro_mean"])
        mlflow.log_metric("cv_f1_macro_std_rf", rf_cv["cv_f1_macro_std"])
        mlflow.log_metric("val_f1_macro_baseline", baseline_val_f1_macro)
        mlflow.log_metric("val_f1_macro_rf", rf_val_f1_macro)

        # Log selection info
        mlflow.set_tag("primary_model", primary_model_name)
        mlflow.set_tag("selection_reason", selection_reason)

        # Log figures as artifacts
        mlflow.log_artifact(str(primary_cm_path), "plots")
        mlflow.log_artifact(str(lr_cm_path), "plots")
        mlflow.log_artifact(str(rf_cm_path), "plots")
        mlflow.log_artifact(str(dist_path), "plots")
        mlflow.log_artifact(str(length_path), "plots")
        mlflow.log_artifact(str(metrics_file), "metrics")

        logger.info(f"MLflow run ID: {run.info.run_id}")

    # Print summary
    logger.info("=== TEST METRICS (LogisticRegression) ===")
    for k, v in test_results["logistic_regression"]["metrics"].items():
        logger.info("  %s: %.4f", k, v)

    logger.info("=== TEST METRICS (RandomForest) ===")
    for k, v in test_results["random_forest"]["metrics"].items():
        logger.info("  %s: %.4f", k, v)

    logger.info("=== MAJORITY BASELINE (class %d) ===", baseline_metrics["most_frequent_class"])
    logger.info("  accuracy: %.4f", baseline_metrics["accuracy"])
    logger.info("  f1_macro: %.4f", baseline_metrics["f1_macro"])

    logger.info("=== SELECTION ===")
    logger.info("  Primary model: %s", primary_model_name)
    logger.info("  Reason: %s", selection_reason)


if __name__ == "__main__":
    main()
>>>>>>> teammate/main
