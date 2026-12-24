import math

import pandas as pd
import pytest

from skillbridge.match import load_index, top_k


def write_jobs(path, versions=(2, 2, 2)):
    pd.DataFrame({
        "id": ["a", "b", "c"], "title": ["Data", "Nurse", "Engineer"],
        "company": ["X", None, "Z"], "location": ["Leeds"] * 3,
        "salary_min": [30000.0, math.nan, 28000.0], "salary_max": [40000.0, math.nan, 35000.0],
        "salary_is_predicted": [False, None, True], "url": ["u1", "u2", "u3"],
        "embedding": [[1.0, 0.0], [0.0, 1.0], [0.7, 0.7]], "model_version": list(versions),
    }).to_parquet(path)


def test_top_k_orders_by_cosine_and_cleans_missing(tmp_path):
    write_jobs(tmp_path / "jobs.parquet")
    hits = top_k(load_index(tmp_path / "jobs.parquet"), [0.0, 2.0], k=2)
    assert [h["id"] for h in hits] == ["b", "c"]
    assert hits[0]["score"] == pytest.approx(1.0)
    assert hits[0]["salary_min"] is None and hits[0]["company"] is None


def test_load_refuses_mixed_model_versions(tmp_path):
    write_jobs(tmp_path / "jobs.parquet", versions=(2, 2, 1))
    with pytest.raises(ValueError):
        load_index(tmp_path / "jobs.parquet")