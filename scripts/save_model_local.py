"""Save the MiniLM PyFunc locally with MLflow, load it back, and check its output."""
import os 
import shutil
from pathlib import Path

import mlflow
import pandas as pd

from skillbridge.pyfunc import MiniLMEmbedder

os.environ["MLFLOW_LOG_UV_FILES"] = "false"  # package only pinned requirements, not uv.lock

WEIGHTS = "models/paraphrase-MiniLM-L3-v2"
OUT = Path("build/embedder_local")
PIP = ["mlflow==3.12.0", "torch==2.16.0", "transformers==5.27.1", "tokenizers==0.23.3", "pandas==2.3.3"]
EXAMPLE = pd.DataFrame({"text": ["Python, SQL, pandas", "Deep learning with PyTorch"]})


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    mlflow.pyfunc.save_model(
        path=str(OUT),
        python_model="serving/embedder_model.py",
        artifacts={"model_dir": WEIGHTS},
        code_paths=["src/skillbridge"],
        pip_requirements=PIP,
        input_example=EXAMPLE,
    )
    loaded = mlflow.pyfunc.load_model(str(OUT))
    print("signature:", loaded.metadata.signature)
    vectors = loaded.predict(EXAMPLE)
    print("type:", type(vectors).__name__, "| rows:", len(vectors), "| dims:", len(vectors[0]))
    print("files:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()