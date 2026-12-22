"""MLflow PyFunc wrapper: a DataFrame with a 'text' column in, 384-number vectors out."""
import mlflow
import pandas as pd

from skillbridge.embed import embed, load

BATCH_SIZE = 64


class MiniLMEmbedder(mlflow.pyfunc.PythonModel):
    """Serves paraphrase-MiniLM-L3-v2 with masked mean pooling."""

    def load_context(self, context) -> None:
        """Load tokenizer and weights from the model's packed artifacts (no internet)."""
        self.tokenizer, self.model = load(context.artifacts["model_dir"])

    def predict(self, context, model_input: pd.DataFrame, params=None) -> list[list[float]]:
        """Embed the 'text' column in batches. Returns plain lists, never tensors."""
        texts = model_input["text"].astype(str).tolist()
        vectors: list[list[float]] = []
        for start in range(0, len(texts), BATCH_SIZE):
            vectors.extend(embed(texts[start:start + BATCH_SIZE], self.tokenizer, self.model))
        return vectors