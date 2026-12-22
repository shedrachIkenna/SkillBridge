from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from skillbridge.pyfunc import MiniLMEmbedder

LOCAL = Path("models/paraphrase-MiniLM-L3-v2")


@pytest.mark.skipif(not LOCAL.exists(), reason="run scripts/download_model.py first")
def test_predict_returns_plain_lists_in_order():
    m = MiniLMEmbedder()
    m.load_context(SimpleNamespace(artifacts={"model_dir": str(LOCAL)}))
    texts = [f"skill number {i}" for i in range(130)]  # more than 2 batches
    out = m.predict(None, pd.DataFrame({"text": texts}))
    assert type(out) is list and type(out[0]) is list and type(out[0][0]) is float
    assert len(out) == 130 and len(out[0]) == 384
    single = m.predict(None, pd.DataFrame({"text": [texts[129]]}))[0]
    assert max(abs(a - b) for a, b in zip(out[129], single)) < 1e-5