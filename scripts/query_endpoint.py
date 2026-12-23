"""Send test texts to the live endpoint and compare its vectors with local embed()."""
import time

import torch
import torch.nn.functional as F
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

from skillbridge.embed import embed, load

ENDPOINT = "skillbridge-embedder"
TEXTS = ["Python, SQL, pandas, data analysis", "Deep learning with PyTorch, machine learning",
         "Mechanical design, CAD, SolidWorks"]


def main() -> None:
    load_dotenv()
    w = WorkspaceClient()
    start = time.perf_counter()
    resp = w.serving_endpoints.query(ENDPOINT, dataframe_records=[{"text": t} for t in TEXTS])
    seconds = time.perf_counter() - start

    remote = torch.tensor(resp.predictions)
    local = torch.tensor(embed(TEXTS, *load("models/paraphrase-MiniLM-L3-v2")))
    print(f"response time: {seconds:.1f}s | shape: {tuple(remote.shape)}")
    print("endpoint vs local:", [round(x, 6) for x in F.cosine_similarity(remote, local).tolist()])

    sims = F.cosine_similarity(remote.unsqueeze(1), remote.unsqueeze(0), dim=-1)
    for text, row in zip(TEXTS, sims.tolist()):
        print(f"{text[:30]:<30}", [round(x, 2) for x in row])


if __name__ == "__main__":
    main()