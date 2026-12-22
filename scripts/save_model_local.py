"""Save the MiniLM PyFunc locally with MLflow, load it back, and check its output."""
import os
import shutil
from pathlib import Path

os.environ["MLFLOW_LOG_UV_FILES"] = "false"  # package only our pinned requirements, not uv.lock

import mlflow  # noqa: E402

from skillbridge.model_spec import EXAMPLE, package_kwargs  # noqa: E402

OUT = Path("build/embedder_local")


def main() -> None:
    shutil.rmtree(OUT, ignore_errors=True)
    mlflow.pyfunc.save_model(path=str(OUT), **package_kwargs())
    loaded = mlflow.pyfunc.load_model(str(OUT))
    print("signature:", loaded.metadata.signature)
    vectors = loaded.predict(EXAMPLE)
    print("type:", type(vectors).__name__, "| rows:", len(vectors), "| dims:", len(vectors[0]))
    print("files:", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()