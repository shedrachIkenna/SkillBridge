from pathlib import Path

import pytest
import torch
import torch.nn.functional as F

from skillbridge.embed import embed, load, mean_pool

LOCAL = Path("models/paraphrase-MiniLM-L3-v2")
TEXTS = ["Python", "SQL, pandas, PyTorch and data cleaning for survey analysis",
         "Built a deep learning image classifier and deployed it with FastAPI on AWS " * 10]


def test_mean_pool_ignores_padding():
    vecs = torch.tensor([[[1.0], [3.0], [100.0]]])  # third token is padding
    mask = torch.tensor([[1, 1, 0]])
    assert mean_pool(vecs, mask).item() == 2.0


@pytest.mark.skipif(not LOCAL.exists(), reason="run scripts/download_model.py first")
def test_matches_sentence_transformers():
    from sentence_transformers import SentenceTransformer
    ours = torch.tensor(embed(TEXTS, *load(str(LOCAL))))
    ref = torch.tensor(SentenceTransformer("sentence-transformers/paraphrase-MiniLM-L3-v2").encode(TEXTS))
    sims = F.cosine_similarity(ours, ref)
    print("cosine per text:", sims.tolist())
    assert ours.shape == (3, 384)
    assert (sims > 0.999).all()