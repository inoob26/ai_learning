# syntax=docker/dockerfile:1.7
FROM python:3.14-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=pyproject.toml,target=/tmp/build/pyproject.toml \
    --mount=type=bind,source=uv.lock,target=/tmp/build/uv.lock \
    cd /tmp/build && uv sync --frozen --no-install-project --no-dev

COPY ./app/ /app/
COPY pyproject.toml uv.lock /tmp/build/

RUN --mount=type=cache,target=/root/.cache/uv \
    cd /tmp/build && uv sync --frozen --no-dev

RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p /home/appuser/.cache/huggingface /root/.cache/huggingface \
    && chown -R appuser:appuser /app /opt/venv /home/appuser

USER appuser
ENV HF_HOME=/home/appuser/.cache/huggingface

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
