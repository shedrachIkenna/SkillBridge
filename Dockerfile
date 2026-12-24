FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.12.9 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /app

# 1. Backend packages only (cached until pyproject.toml or uv.lock change)
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-group pipeline --no-install-project

# 2. Our code, then install it into the same environment
COPY src ./src
RUN uv sync --frozen --no-dev --no-group pipeline

# 3. The job vectors (public job ads only, no personal data)
COPY data/processed/job_embeddings_v2.parquet data/processed/

RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["sh", "-c", "/app/.venv/bin/uvicorn skillbridge.api:app --host 0.0.0.0 --port ${PORT:-8000}"]