"""Models-from-code entry point: MLflow runs this file to build the embedder."""
import mlflow

from skillbridge.pyfunc import MiniLMEmbedder

mlflow.models.set_model(MiniLMEmbedder())