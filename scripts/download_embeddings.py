"""Download the job embeddings Parquet file from the exports volume and check it."""
import shutil
from pathlib import Path

import pandas as pd
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv

NAME = "job_embeddings_v2.parquet"
REMOTE = f"/Volumes/workspace/skillbridge/exports/{NAME}"
LOCAL = Path("data/processed") / NAME


def main() -> None:
    """Copy the file locally, then print basic checks."""
    load_dotenv()
    w = WorkspaceClient()
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    resp = w.files.download(REMOTE)
    with LOCAL.open("wb") as f:
        shutil.copyfileobj(resp.contents, f)

    df = pd.read_parquet(LOCAL)
    dims = df["embedding"].map(len)
    print(f"{LOCAL} | {LOCAL.stat().st_size / 1e6:.1f} MB")
    print(f"rows {len(df)} | unique ids {df['id'].nunique()} | dims {dims.min()}-{dims.max()}")
    print("model versions:", sorted(df["model_version"].unique()))
    print(df[["title", "company", "location"]].head(3).to_string(index=False))


if __name__ == "__main__":
    main()