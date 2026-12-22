"""Download paraphrase-MiniLM-L3-v2 and save the tokenizer and weights to models/."""
from pathlib import Path

from transformers import AutoModel, AutoTokenizer

MODEL_ID = "sentence-transformers/paraphrase-MiniLM-L3-v2"
OUT = Path("models/paraphrase-MiniLM-L3-v2")


def main() -> None:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModel.from_pretrained(MODEL_ID)

    OUT.mkdir(parents=True, exist_ok=True)
    tokenizer.save_pretrained(OUT)
    model.save_pretrained(OUT)

    n_params = sum(p.numel() for p in model.parameters())
    print("files:", sorted(p.name for p in OUT.iterdir()))
    print(f"parameters: {n_params:,}")
    print("hidden size:", model.config.hidden_size)
    print("layers:", model.config.num_hidden_layers)


if __name__ == "__main__":
    main()