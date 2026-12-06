FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

WORKDIR /app

COPY construcao-app/pyproject.toml ./
COPY construcao-app/uv.lock ./
COPY construcao-app/README.md ./README.md
COPY construcao-app/src ./src

RUN uv sync --locked --no-dev --no-editable

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

CMD ["empresaconstrucao"]