<<<<<<< HEAD
"""Feature engineering stage for Phase 1 MLOps pipeline.

Extracts text features using TF-IDF vectorization. Fits exclusively on
training partition to prevent test leakage and serializes the fitted
vectorizer for inference and evaluation.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Sequence

# Ensure project root is in sys.path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
=======
#!/usr/bin/env python3
"""
Build feature pipeline for interview answer quality classification.

Creates a scikit-learn ColumnTransformer combining:
- TF-IDF on candidate_answer (fitted on train only)
- Engineered numeric features: length stats, cosine similarity to reference_answer

Saves fitted pipeline to models/feature_pipeline.joblib.
"""

import logging
from pathlib import Path
>>>>>>> teammate/main

import joblib
import numpy as np
import pandas as pd
<<<<<<< HEAD
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer

from src.utils.config import get_logger, load_params

logger = get_logger("src.features.build_features")

# Explicit definition of input columns used for model training.
# All score columns, target labels, and metadata are strictly excluded
# to prevent target leakage.
FEATURE_INPUT_COLUMNS: list[str] = ["question", "candidate_answer"]
TARGET_COLUMN: str = "quality_label"


def prepare_text_corpus(df: pd.DataFrame, text_columns: Sequence[str] | None = None) -> list[str]:
    """Combines configured text columns into a clean text representation.

    Supports both domain classification (where only 'question' is available)
    and candidate-answer quality grading (where 'question' and 'candidate_answer' are combined).

    Args:
        df: Input DataFrame.
        text_columns: Optional sequence of text columns to use.

    Returns:
        List of concatenated text strings for TF-IDF feature extraction.

    Raises:
        ValueError: If required text columns are missing.
    """
    if text_columns is not None:
        cols = [c for c in text_columns if c]
    elif "domain" in df.columns and "candidate_answer" not in df.columns:
        cols = ["question"]
    else:
        cols = FEATURE_INPUT_COLUMNS

    for col in cols:
        if col not in df.columns:
            raise ValueError(
                f"Required input feature column '{col}' missing from DataFrame. "
                f"Available: {list(df.columns)}."
            )

    if len(cols) == 1:
        return df[cols[0]].astype(str).str.strip().tolist()

    combined = df[cols[0]].astype(str).str.strip() + " [SEP] " + df[cols[1]].astype(str).str.strip()
    return combined.tolist()


def create_vectorizer(tfidf_params: dict[str, Any] | None = None) -> TfidfVectorizer:
    """Instantiates a scikit-learn TfidfVectorizer with configured parameters.

    Args:
        tfidf_params: Dictionary of TF-IDF hyperparameters from params.yaml.

    Returns:
        Configured TfidfVectorizer instance.
    """
    params = tfidf_params or {}

    max_features = params.get("max_features", 5000)
    ngram_range_raw = params.get("ngram_range", [1, 2])
    ngram_range = tuple(ngram_range_raw) if isinstance(ngram_range_raw, list) else ngram_range_raw
    stop_words = params.get("stop_words", "english")
    min_df = params.get("min_df", 2)
    sublinear_tf = params.get("sublinear_tf", True)

    logger.info(
        f"Configuring TfidfVectorizer: max_features={max_features}, "
        f"ngram_range={ngram_range}, stop_words={stop_words}, "
        f"min_df={min_df}, sublinear_tf={sublinear_tf}"
    )

    return TfidfVectorizer(
        max_features=max_features,
        ngram_range=ngram_range,
        stop_words=stop_words,
        min_df=min_df,
        sublinear_tf=sublinear_tf,
    )


def fit_feature_pipeline(
    train_df: pd.DataFrame,
    tfidf_params: dict[str, Any] | None = None,
    text_columns: Sequence[str] | None = None,
) -> TfidfVectorizer:
    """Fits TF-IDF vectorizer on training data exclusively to prevent leakage.

    Args:
        train_df: Training DataFrame containing text columns.
        tfidf_params: Hyperparameter dictionary for TF-IDF.
        text_columns: Optional sequence of text columns.

    Returns:
        Fitted TfidfVectorizer.

    Raises:
        ValueError: If train_df is empty.
    """
    if train_df.empty:
        raise ValueError("Cannot fit feature pipeline on empty training DataFrame.")

    corpus = prepare_text_corpus(train_df, text_columns=text_columns)
    vectorizer = create_vectorizer(tfidf_params)

    # For tiny datasets in tests, min_df=2 might fail if terms occur only once
    if len(train_df) < 5 and vectorizer.min_df > 1:
        logger.warning(
            f"Training set has only {len(train_df)} rows. Adjusting min_df from {vectorizer.min_df} to 1."
        )
        vectorizer.min_df = 1

    logger.info(f"Fitting TF-IDF vectorizer on {len(corpus)} training samples...")
    vectorizer.fit(corpus)
    logger.info(f"Vectorizer fitted successfully. Vocabulary size: {len(vectorizer.vocabulary_)}.")

    return vectorizer


def transform_features(
    df: pd.DataFrame,
    vectorizer: TfidfVectorizer,
    target_column: str | None = None,
    text_columns: Sequence[str] | None = None,
) -> tuple[sparse.csr_matrix, np.ndarray | None]:
    """Transforms a DataFrame using a fitted vectorizer and extracts labels if present.

    Args:
        df: Input DataFrame.
        vectorizer: Fitted TfidfVectorizer.
        target_column: Optional target column name to extract (defaults to TARGET_COLUMN or 'domain').
        text_columns: Optional text columns to use.

    Returns:
        Tuple of (feature_matrix_X, target_labels_y_or_None).
    """
    corpus = prepare_text_corpus(df, text_columns=text_columns)
    x_matrix = vectorizer.transform(corpus)

    y_labels: np.ndarray | None = None
    target_col = target_column
    if target_col is None:
        target_col = "domain" if "domain" in df.columns else TARGET_COLUMN

    if target_col in df.columns:
        y_labels = df[target_col].to_numpy()

    return x_matrix, y_labels


def build_features(
    train_path: str | Path,
    output_model_path: str | Path,
    tfidf_params: dict[str, Any] | None = None,
) -> TfidfVectorizer:
    """Pipeline entrypoint: loads train data, fits vectorizer, and serializes artifact.

    Args:
        train_path: Path to processed train.parquet.
        output_model_path: Path to save models/tfidf_vectorizer.joblib.
        tfidf_params: Optional TF-IDF parameters.

    Returns:
        Fitted TfidfVectorizer.

    Raises:
        FileNotFoundError: If train_path does not exist.
    """
    train_file = Path(train_path)
    out_file = Path(output_model_path)

    if not train_file.is_file():
        raise FileNotFoundError(
            f"Processed training set not found at '{train_file.resolve()}'. "
            "Please run the preprocess stage first."
        )

    logger.info(f"Loading training data from '{train_file}'...")
    train_df = pd.read_parquet(train_file)
    logger.info(f"Loaded {len(train_df)} training samples.")

    vectorizer = fit_feature_pipeline(train_df, tfidf_params=tfidf_params)

    out_file.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, out_file)
    logger.info(f"Saved fitted TF-IDF vectorizer artifact to '{out_file}'.")

    return vectorizer


def main() -> None:
    """CLI entrypoint for DVC feature_engineering stage."""
    parser = argparse.ArgumentParser(description="Fit TF-IDF feature pipeline on train data.")
    parser.add_argument(
        "--train-data",
        type=str,
        default="data/processed/train.parquet",
        help="Path to training Parquet split.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="models/tfidf_vectorizer.joblib",
        help="Path to save fitted vectorizer artifact.",
    )
    args = parser.parse_args()

    params = load_params()
    tfidf_params = params.get("features", {}).get("tfidf", {})

    build_features(
        train_path=args.train_data,
        output_model_path=args.output,
        tfidf_params=tfidf_params,
    )


if __name__ == "__main__":
    main()
=======
import yaml
from scipy.sparse import hstack, csr_matrix
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d] - %(message)s",
)
logger = logging.getLogger(__name__)


def load_params(params_path: Path) -> dict:
    with open(params_path, "r") as f:
        return yaml.safe_load(f)


class TextLengthFeatures(BaseEstimator, TransformerMixin):
    """Extract text length features from candidate_answer."""

    def __init__(self, include_length: bool = True):
        self.include_length = include_length

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        if not self.include_length:
            return np.empty((len(X), 0))

        # Handle both Series and DataFrame input
        if isinstance(X, pd.DataFrame):
            texts = X.iloc[:, 0].fillna("").astype(str).tolist()
        else:
            texts = X.fillna("").astype(str).tolist()

        features = []
        for text in texts:
            # Character count
            char_count = len(text)

            # Token count (split on whitespace)
            tokens = text.split()
            token_count = len(tokens)

            # Sentence count (split on .!?)
            import re
            sentences = re.split(r'[.!?]+', text)
            sentence_count = len([s for s in sentences if s.strip()])

            # Unique token ratio
            unique_tokens = len(set(tokens)) if tokens else 0
            unique_token_ratio = unique_tokens / token_count if token_count > 0 else 0.0

            # Mean word length
            mean_word_length = np.mean([len(t) for t in tokens]) if tokens else 0.0

            features.append([
                char_count,
                token_count,
                sentence_count,
                unique_token_ratio,
                mean_word_length,
            ])

        return np.array(features, dtype=np.float32)

    def get_feature_names_out(self, input_features=None):
        if not self.include_length:
            return np.array([], dtype=object)
        return np.array([
            "char_count",
            "token_count",
            "sentence_count",
            "unique_token_ratio",
            "mean_word_length",
        ], dtype=object)


class ReferenceSimilarityFeatures(BaseEstimator, TransformerMixin):
    """Extract cosine similarity between candidate_answer and reference_answer using TF-IDF."""

    def __init__(self, include_reference_similarity: bool = True):
        self.include_reference_similarity = include_reference_similarity
        self.tfidf_vectorizer_ = None

    def fit(self, X, y=None):
        if not self.include_reference_similarity:
            return self

        # X is a DataFrame with 'candidate_answer' and 'reference_answer' columns
        candidate_texts = X['candidate_answer'].fillna("").astype(str).tolist()
        reference_texts = X['reference_answer'].fillna("").astype(str).tolist()

        # Fit TF-IDF on both candidate and reference texts combined
        all_texts = candidate_texts + reference_texts
        self.tfidf_vectorizer_ = TfidfVectorizer(
            max_features=5000,
            ngram_range=(1, 2),
            stop_words="english",
            min_df=2,
            sublinear_tf=True,
        )
        self.tfidf_vectorizer_.fit(all_texts)
        return self

    def transform(self, X):
        if not self.include_reference_similarity:
            return np.empty((len(X), 0))

        # Handle both Series and DataFrame input
        if isinstance(X, pd.DataFrame):
            candidate_texts = X['candidate_answer'].fillna("").astype(str).tolist()
            reference_texts = X['reference_answer'].fillna("").astype(str).tolist()
        else:
            # Fallback - should not happen with ColumnTransformer
            candidate_texts = X.fillna("").astype(str).tolist()
            reference_texts = []

        # Transform both
        candidate_tfidf = self.tfidf_vectorizer_.transform(candidate_texts)
        reference_tfidf = self.tfidf_vectorizer_.transform(reference_texts)

        # Compute cosine similarity row-wise
        similarities = []
        for i in range(len(candidate_texts)):
            cand_vec = candidate_tfidf[i]
            ref_vec = reference_tfidf[i]

            # Cosine similarity = (A·B) / (||A|| * ||B||)
            dot_product = cand_vec.dot(ref_vec.T).toarray()[0, 0]
            cand_norm = np.sqrt(cand_vec.dot(cand_vec.T).toarray()[0, 0])
            ref_norm = np.sqrt(ref_vec.dot(ref_vec.T).toarray()[0, 0])

            if cand_norm > 0 and ref_norm > 0:
                sim = dot_product / (cand_norm * ref_norm)
            else:
                sim = 0.0

            # Clamp to [0, 1]
            sim = max(0.0, min(1.0, sim))
            similarities.append(sim)

        return np.array(similarities, dtype=np.float32).reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        if not self.include_reference_similarity:
            return np.array([], dtype=object)
        return np.array(["candidate_reference_cosine_sim"], dtype=object)


def build_feature_pipeline(params: dict) -> ColumnTransformer:
    """Build the feature extraction pipeline."""
    tfidf_params = params["features"]["tfidf"]
    eng_params = params["features"]["engineered_features"]

    # TF-IDF on candidate_answer only
    tfidf = TfidfVectorizer(
        max_features=tfidf_params["max_features"],
        ngram_range=tuple(tfidf_params["ngram_range"]),
        stop_words=tfidf_params["stop_words"],
        min_df=tfidf_params["min_df"],
        sublinear_tf=tfidf_params["sublinear_tf"],
    )

    # Engineered features
    length_features = TextLengthFeatures(include_length=eng_params["include_length"])
    ref_sim_features = ReferenceSimilarityFeatures(
        include_reference_similarity=eng_params["include_reference_similarity"]
    )

    # ColumnTransformer: specify which columns go to which transformer
    # We pass the full DataFrame to each transformer
    transformers = [
        ("tfidf", tfidf, "candidate_answer"),
        ("length_features", length_features, ["candidate_answer"]),
        ("ref_sim_features", ref_sim_features, ["candidate_answer", "reference_answer"]),
    ]

    pipeline = ColumnTransformer(
        transformers=transformers,
        remainder="drop",
        sparse_threshold=0.3,  # Keep sparse for TF-IDF, dense for others
        n_jobs=None,
    )

    return pipeline


def transform_data(pipeline: ColumnTransformer, df: pd.DataFrame) -> csr_matrix:
    """Transform data using fitted pipeline."""
    return pipeline.transform(df)


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    params = load_params(project_root / "params.yaml")

    processed_dir = project_root / params["data"]["processed_data_dir"]
    models_dir = project_root / "models"

    logger.info("Loading train/val/test data...")
    train_df = pd.read_parquet(processed_dir / "train.parquet")
    val_df = pd.read_parquet(processed_dir / "val.parquet")
    test_df = pd.read_parquet(processed_dir / "test.parquet")

    logger.info("Train: %d rows, Val: %d rows, Test: %d rows",
                len(train_df), len(val_df), len(test_df))

    # Build pipeline
    logger.info("Building feature pipeline...")
    pipeline = build_feature_pipeline(params)

    # Fit on train only
    logger.info("Fitting pipeline on train data...")
    X_train = pipeline.fit_transform(train_df)

    # Transform val and test
    logger.info("Transforming val and test data...")
    X_val = pipeline.transform(val_df)
    X_test = pipeline.transform(test_df)

    logger.info("Feature shapes - Train: %s, Val: %s, Test: %s",
                X_train.shape, X_val.shape, X_test.shape)

    # Verify shapes match (same number of features)
    assert X_train.shape[1] == X_val.shape[1] == X_test.shape[1], \
        "Feature dimension mismatch across splits"

    # Save pipeline
    models_dir.mkdir(parents=True, exist_ok=True)
    pipeline_path = models_dir / "feature_pipeline.joblib"
    joblib.dump(pipeline, pipeline_path)
    logger.info("Saved feature pipeline to %s", pipeline_path)

    # Log feature names
    feature_names = pipeline.get_feature_names_out()
    logger.info("Total features: %d", len(feature_names))
    logger.info("First 20 feature names: %s", feature_names[:20])

    # Quick sanity check on cosine similarity range
    # The reference similarity is the last feature if included
    if params["features"]["engineered_features"]["include_reference_similarity"]:
        ref_sim_idx = -1
        train_ref_sim = X_train[:, ref_sim_idx].toarray().flatten() if hasattr(X_train, "toarray") else X_train[:, ref_sim_idx]
        logger.info("Train cosine similarity range: [%.4f, %.4f]",
                    train_ref_sim.min(), train_ref_sim.max())
        assert 0.0 <= train_ref_sim.min() <= train_ref_sim.max() <= 1.0, \
            "Cosine similarity out of [0, 1] range"

    logger.info("Feature engineering complete")


if __name__ == "__main__":
    main()
>>>>>>> teammate/main
