"""Turn texts into sentence vectors with MiniLM and masked mean pooling."""
import torch
from transformers import AutoModel, AutoTokenizer

MAX_TOKENS = 128  # the model's trained limit; longer texts are cut


def load(path: str):
    """Load tokenizer and model from a local folder, offline, in eval mode."""
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModel.from_pretrained(path, local_files_only=True)
    model.eval()
    return tokenizer, model


def mean_pool(token_vectors: torch.Tensor, attention_mask: torch.Tensor) -> torch.Tensor:
    """Average token vectors over real tokens only (mask 1), ignoring padding (mask 0)."""
    mask = attention_mask.unsqueeze(-1).to(token_vectors.dtype)
    summed = (token_vectors * mask).sum(dim=1)
    counts = mask.sum(dim=1).clamp(min=1e-9)
    return summed / counts


def embed(texts: list[str], tokenizer, model) -> list[list[float]]:
    """Return one 384-number vector per text, as plain Python lists."""
    batch = tokenizer(texts, padding=True, truncation=True, max_length=MAX_TOKENS, return_tensors="pt")
    with torch.no_grad():
        out = model(**batch)
    return mean_pool(out.last_hidden_state, batch["attention_mask"]).tolist()