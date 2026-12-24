"""Find the job ads closest to a skills vector by cosine similarity."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_VERSION = 2
DISPLAY = ["id", "title", "company", "location", "salary_min", "salary_max",
           "salary_is_predicted", "url"]


@dataclass
class JobIndex:
    jobs: pd.DataFrame    # display columns, one row per ad
    vectors: np.ndarray   # shape (n_ads, dims), every row scaled to length 1


def normalise(m: np.ndarray) -> np.ndarray:
    """Scale vectors to length 1 so a dot product equals cosine similarity."""
    return m / np.clip(np.linalg.norm(m, axis=-1, keepdims=True), 1e-12, None)


def load_index(path: Path) -> JobIndex:
    """Load the Parquet export and refuse vectors from another model version."""
    df = pd.read_parquet(path)
    if set(df["model_version"]) != {MODEL_VERSION}:
        raise ValueError(f"job vectors are not all from model version {MODEL_VERSION}")
    vectors = normalise(np.stack(df["embedding"].to_numpy()).astype(np.float32))
    return JobIndex(df[DISPLAY].reset_index(drop=True), vectors)


def top_k(index: JobIndex, query: list[float], k: int = 10) -> list[dict]:
    """Return the k closest ads as plain dicts, best first, with a score."""
    scores = index.vectors @ normalise(np.asarray(query, dtype=np.float32))
    best = np.argsort(-scores)[:k]
    rows = index.jobs.iloc[best].assign(score=scores[best].astype(float).round(4))
    return rows.astype(object).where(rows.notna(), None).to_dict(orient="records")