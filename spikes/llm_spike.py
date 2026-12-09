"""Spike: one call to Claude to pull skills from a fake CV snippet"""

import anthropic 
from dotenv import load_dotenv

MODEL = "claude-opus-5-5"
FAKE_CV = (
    "MSc Data Science student. Built a PyTorch image classifier, "
    "cleaned survey data with pandas, and wrote SQL reports in PostgresSQL"
)

PROMPT = "List the skills in this CV as a JSON array of short strings. Return only the array.\n\nCV\n"

def main() -> None:
    load_dotenv()
    client = anthropic.Anthropic()
    response = client.beta.messages.create(
        model = MODEL, 
        max_tokens=16000, 
        output_config={"effort": "medium"}, 
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": PROMPT + FAKE_CV}], 
    )

    print("stop_reason", response.stop_reason)
    print("served by", response.model)
    for block in response.content:
        if block.type == "text":
            print(block.text)
    print("tokens in/out:", response.usage.input_tokens, response.usage.output_tokens)


if __name__ == "__main__":
    main() 
