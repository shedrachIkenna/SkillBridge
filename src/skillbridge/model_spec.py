"""What goes into the embedder MLflow package: one definition for local and Databricks logging."""
import pandas as pd

WEIGHTS = "models/paraphrase-MiniLM-L3-v2"
MODEL_CODE = "serving/embedder_model.py"
PIP = [
    "--extra-index-url https://download.pytorch.org/whl/cpu",
    "mlflow==3.12.0",
    "torch==2.16.0+cpu",
    "transformers==5.27.1",
    "tokenizers==0.23.3",
    "pandas==2.3.3",
]
EXAMPLE = pd.DataFrame({"text": ["Python, SQL, pandas", "Deep learning with PyTorch"]})


def package_kwargs() -> dict:
    """Arguments shared by mlflow.pyfunc.save_model and log_model."""
    return {
        "python_model": MODEL_CODE,
        "artifacts": {"model_dir": WEIGHTS},
        "code_paths": ["src/skillbridge"],
        "pip_requirements": PIP,
        "input_example": EXAMPLE,
    }