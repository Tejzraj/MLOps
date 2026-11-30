<<<<<<< HEAD
"""Data preprocessing and group-aware partitioning stage for Phase 1 MLOps pipeline.

Performs conservative text normalization, enforces Zero-Null integrity,
and generates leakage-safe train/val/test splits grouped strictly by question_id.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Sequence

# Ensure project root is in sys.path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import numpy as np
import pandas as pd

from src.utils.config import compute_data_fingerprint, get_logger, load_params

logger = get_logger("src.data.preprocess")


def normalize_text_conservatively(text: str) -> str:
    """Cleans whitespace and Unicode spaces while preserving technical terms and punctuation.

    Avoids lowercasing acronyms, stripping code symbols, or destroying code constructs.

    Args:
        text: Raw text string.

    Returns:
        Conservatively normalized string.
    """
    if not isinstance(text, str):
        return ""
    # Normalize non-breaking spaces and exotic Unicode whitespace
    cleaned = text.replace("\u00a0", " ").replace("\u200b", "")
    # Normalize excessive interior whitespace and linebreaks into clean single spaces
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    cleaned = re.sub(r"\n\s*\n+", "\n", cleaned)
    return cleaned.strip()


def group_aware_split(
    df: pd.DataFrame,
    group_column: str = "question_id",
    test_size: float = 0.20,
    val_size: float = 0.10,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Splits DataFrame into train, val, and test partitions grouped by question_id.

    Guarantees zero question leakage: all candidate responses belonging to a given
    question exist strictly in one partition.

    Args:
        df: Input DataFrame.
        group_column: Column name containing group IDs (default 'question_id').
        test_size: Proportion of unique groups for test set (e.g. 0.20).
        val_size: Proportion of unique groups for validation set (e.g. 0.10).
        random_state: Seed for reproducible random group shuffling.

    Returns:
        Tuple of (train_df, val_df, test_df).

    Raises:
        ValueError: If group_column is missing, split ratios are invalid, or there
            are insufficient groups to create non-empty partitions.
    """
    if group_column not in df.columns:
        raise ValueError(
            f"Group column '{group_column}' not found in DataFrame. Available: {list(df.columns)}."
        )

    unique_groups: list[str] = sorted(df[group_column].unique().tolist())
    n_groups = len(unique_groups)

    if n_groups < 3:
        raise ValueError(
            f"Dataset has only {n_groups} unique '{group_column}' group(s). "
            "At least 3 distinct question groups are required to create non-empty "
            "train, validation, and test splits."
        )

    if test_size <= 0.0 or val_size < 0.0 or (test_size + val_size) >= 1.0:
        raise ValueError(
            f"Invalid split proportions (test_size={test_size}, val_size={val_size}). "
            "Proportions must be positive and their sum strictly less than 1.0."
        )

    # Deterministic shuffling of question groups
    rng = np.random.default_rng(random_state)
    shuffled_groups = rng.permutation(unique_groups).tolist()

    n_test = max(1, int(round(n_groups * test_size)))
    n_val = max(1, int(round(n_groups * val_size)))

    # Ensure train partition retains at least 1 group
    if n_test + n_val >= n_groups:
        n_test = 1
        n_val = 1

    test_groups: set[str] = set(shuffled_groups[:n_test])
    val_groups: set[str] = set(shuffled_groups[n_test : n_test + n_val])
    train_groups: set[str] = set(shuffled_groups[n_test + n_val :])

    # Defensive check: zero overlap across sets
    assert len(train_groups & val_groups) == 0, "Train and Val groups overlap!"
    assert len(train_groups & test_groups) == 0, "Train and Test groups overlap!"
    assert len(val_groups & test_groups) == 0, "Val and Test groups overlap!"

    train_df = df[df[group_column].isin(train_groups)].copy().reset_index(drop=True)
    val_df = df[df[group_column].isin(val_groups)].copy().reset_index(drop=True)
    test_df = df[df[group_column].isin(test_groups)].copy().reset_index(drop=True)

    if train_df.empty or val_df.empty or test_df.empty:
        raise ValueError(
            f"Split produced an empty partition: train={len(train_df)}, "
            f"val={len(val_df)}, test={len(test_df)} rows."
        )

    logger.info(
        f"Group-aware split complete: {n_groups} total questions -> "
        f"Train: {len(train_groups)} questions ({len(train_df)} rows), "
        f"Val: {len(val_groups)} questions ({len(val_df)} rows), "
        f"Test: {len(test_groups)} questions ({len(test_df)} rows)."
    )
=======
#!/usr/bin/env python3
"""
Preprocess interview data: clean text and create grouped train/val/test splits.

Uses GroupShuffleSplit to split by question_id to prevent question leakage.
"""

import logging
import re
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import GroupShuffleSplit

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s",
)
logger = logging.getLogger(__name__)


def load_params(params_path: Path) -> dict:
    with open(params_path, "r") as f:
        return yaml.safe_load(f)


def clean_text(text: str) -> str:
    """Clean text: strip, normalize unicode, collapse repeated spaces. Keep case."""
    if pd.isna(text):
        return ""
    # Normalize unicode (NFC)
    text = text.strip()
    # Collapse repeated whitespace (including newlines, tabs) to single space
    text = re.sub(r"\s+", " ", text)
    return text


def clean_text_columns(df: pd.DataFrame, text_columns: dict) -> pd.DataFrame:
    """Apply text cleaning to specified columns."""
    df = df.copy()
    for logical_name, col_name in text_columns.items():
        if col_name in df.columns:
            df[col_name] = df[col_name].apply(clean_text)
            logger.debug("Cleaned text column: %s", col_name)
    return df


def grouped_split(
    df: pd.DataFrame,
    group_column: str,
    test_size: float,
    validation_size: float,
    random_state: int,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split DataFrame by group_column using GroupShuffleSplit in two steps.

    Step 1: Split off test set (test_size fraction of groups)
    Step 2: Split remaining into train and validation (validation_size / (1 - test_size) fraction of remaining groups)

    Returns: (train_df, val_df, test_df)
    """
    groups = df[group_column].values

    # Step 1: test vs (train + val)
    gss_test = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_val_idx, test_idx = next(gss_test.split(df, groups=groups))

    train_val_df = df.iloc[train_val_idx].reset_index(drop=True)
    test_df = df.iloc[test_idx].reset_index(drop=True)

    # Step 2: validation vs train from train_val
    # validation fraction of the remaining data
    val_frac = validation_size / (1 - test_size)
    gss_val = GroupShuffleSplit(n_splits=1, test_size=val_frac, random_state=random_state)
    train_val_groups = train_val_df[group_column].values
    train_idx, val_idx = next(gss_val.split(train_val_df, groups=train_val_groups))

    train_df = train_val_df.iloc[train_idx].reset_index(drop=True)
    val_df = train_val_df.iloc[val_idx].reset_index(drop=True)
>>>>>>> teammate/main

    return train_df, val_df, test_df


<<<<<<< HEAD
def preprocess_data(
    input_path: str | Path,
    output_dir: str | Path,
    test_size: float = 0.20,
    val_size: float = 0.10,
    random_state: int = 42,
    text_columns: Sequence[str] = ("question", "candidate_answer", "reference_answer"),
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Loads interim Parquet, cleans text, and writes reproducible processed splits.

    Args:
        input_path: Path to interim loaded Parquet file.
        output_dir: Directory where train.parquet, val.parquet, test.parquet are written.
        test_size: Proportion of question groups for test split.
        val_size: Proportion of question groups for validation split.
        random_state: Random state for deterministic splitting.
        text_columns: List of columns to apply conservative normalization to.

    Returns:
        Tuple of (train_df, val_df, test_df).

    Raises:
        FileNotFoundError: If input interim Parquet does not exist.
    """
    in_file = Path(input_path)
    out_dir = Path(output_dir)

    if not in_file.is_file():
        raise FileNotFoundError(
            f"Input dataset not found at '{in_file.resolve()}'. "
            "Execute the ingestion or load_data stage first."
        )

    logger.info(f"Loading dataset from '{in_file}'...")
    if in_file.suffix == ".csv":
        df = pd.read_csv(in_file)
    else:
        df = pd.read_parquet(in_file)
    logger.info(f"Loaded {len(df)} rows.")

    # Conservative normalization of text fields
    for col in text_columns:
        if col in df.columns:
            logger.info(f"Conservatively normalizing text column '{col}'...")
            df[col] = df[col].astype(str).apply(normalize_text_conservatively)

    # Group-aware train / validation / test partitioning
    grp_col = "group_id" if "group_id" in df.columns else "question_id"
    train_df, val_df, test_df = group_aware_split(
        df=df,
        group_column=grp_col,
        test_size=test_size,
        val_size=val_size,
        random_state=random_state,
    )

    # Save processed splits
    out_dir.mkdir(parents=True, exist_ok=True)
    train_path = out_dir / "train.parquet"
    val_path = out_dir / "val.parquet"
    test_path = out_dir / "test.parquet"

    train_df.to_parquet(train_path, index=False)
    val_df.to_parquet(val_path, index=False)
    test_df.to_parquet(test_path, index=False)

    logger.info(
        f"Saved processed partitions to '{out_dir}':\n"
        f"  - Train: {train_path} ({len(train_df)} rows, SHA256: {compute_data_fingerprint(train_df)[:10]})\n"
        f"  - Val:   {val_path} ({len(val_df)} rows, SHA256: {compute_data_fingerprint(val_df)[:10]})\n"
        f"  - Test:  {test_path} ({len(test_df)} rows, SHA256: {compute_data_fingerprint(test_df)[:10]})"
    )

    return train_df, val_df, test_df


def main() -> None:
    """CLI entrypoint for DVC preprocess stage."""
    parser = argparse.ArgumentParser(description="Preprocess and split dataset by question groups.")
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Path to input dataset file (CSV or Parquet).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="data/processed",
        help="Directory to save train, val, and test splits.",
    )
    args = parser.parse_args()

    params = load_params()
    raw_path = params.get("data", {}).get("raw_data_path", "data/raw/question_bank.csv")
    input_path = args.input or (
        raw_path if Path(raw_path).exists() else "data/interim/loaded_data.parquet"
    )

    split_cfg = params.get("split", {})
    test_size = float(split_cfg.get("test_size", 0.20))
    val_size = float(split_cfg.get("validation_size", 0.10))
    random_state = int(split_cfg.get("random_state", 42))

    preprocess_data(
        input_path=input_path,
        output_dir=args.output_dir,
        test_size=test_size,
        val_size=val_size,
        random_state=random_state,
    )


if __name__ == "__main__":
    main()
=======
def assert_disjoint_splits(
    train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame, group_column: str
) -> None:
    """Assert that question_id sets are pairwise disjoint across splits."""
    train_groups = set(train_df[group_column].unique())
    val_groups = set(val_df[group_column].unique())
    test_groups = set(test_df[group_column].unique())

    train_val_overlap = train_groups & val_groups
    train_test_overlap = train_groups & test_groups
    val_test_overlap = val_groups & test_groups

    if train_val_overlap:
        raise AssertionError(f"Train/Val group overlap: {train_val_overlap}")
    if train_test_overlap:
        raise AssertionError(f"Train/Test group overlap: {train_test_overlap}")
    if val_test_overlap:
        raise AssertionError(f"Val/Test group overlap: {val_test_overlap}")

    logger.info("Split assertions passed: all group sets are disjoint")


def log_split_summary(
    train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame,
    group_column: str, target_column: str, params: dict
) -> None:
    """Log row counts, unique groups, and class distribution for each split."""
    splits = {
        "train": train_df,
        "val": val_df,
        "test": test_df,
    }

    for name, split_df in splits.items():
        n_rows = len(split_df)
        n_groups = split_df[group_column].nunique()
        class_dist = split_df[target_column].value_counts().sort_index()
        logger.info("%s: %d rows, %d unique %s", name, n_rows, n_groups, group_column)
        for cls, count in class_dist.items():
            label = params["data"]["target_classes"].get(cls, str(cls))
            logger.info("  Class %d (%s): %d (%.1f%%)", cls, label, count, 100 * count / n_rows)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    params = load_params(project_root / "params.yaml")

    input_path = project_root / "data/interim/loaded_data.parquet"
    processed_dir = project_root / params["data"]["processed_data_dir"]

    logger.info("Reading validated data from %s", input_path)
    df = pd.read_parquet(input_path)

    # Clean text columns
    logger.info("Cleaning text columns...")
    df = clean_text_columns(df, params["data"]["text_columns"])

    # Grouped split
    split_params = params["split"]
    logger.info("Performing grouped split (test_size=%.2f, validation_size=%.2f, random_state=%d)...",
                split_params["test_size"], split_params["validation_size"], split_params["random_state"])

    train_df, val_df, test_df = grouped_split(
        df=df,
        group_column=split_params["group_column"],
        test_size=split_params["test_size"],
        validation_size=split_params["validation_size"],
        random_state=split_params["random_state"],
    )

    # Assertions
    assert_disjoint_splits(train_df, val_df, test_df, split_params["group_column"])

    # Verify all rows preserved
    total_split = len(train_df) + len(val_df) + len(test_df)
    if total_split != len(df):
        raise AssertionError(f"Row count mismatch: input={len(df)}, splits sum={total_split}")
    logger.info("Row count preserved: %d = %d + %d + %d", len(df), len(train_df), len(val_df), len(test_df))

    # Log summaries
    log_split_summary(train_df, val_df, test_df, split_params["group_column"],
                      params["data"]["target_column"], params)

    # Write outputs
    processed_dir.mkdir(parents=True, exist_ok=True)
    train_df.to_parquet(processed_dir / "train.parquet", index=False)
    val_df.to_parquet(processed_dir / "val.parquet", index=False)
    test_df.to_parquet(processed_dir / "test.parquet", index=False)
    logger.info("Written splits to %s", processed_dir)


if __name__ == "__main__":
    main()
>>>>>>> teammate/main
