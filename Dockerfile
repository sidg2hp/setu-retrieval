FROM node:22-bookworm-slim AS web
WORKDIR /web
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM python:3.12-slim-bookworm AS app
COPY --from=ghcr.io/astral-sh/uv:0.10.9 /uv /usr/local/bin/uv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src \
    HF_HOME=/app/.cache/huggingface SETU_SERVE_WEB=1 SETU_PROCESSING_MODE=hosted SETU_DEVICE=cpu
WORKDIR /app
COPY requirements-cpu.txt ./
RUN uv pip install --system --no-cache torch==2.11.0+cpu --index-url https://download.pytorch.org/whl/cpu
RUN uv pip install --system --no-cache --no-deps -r requirements-cpu.txt && uv pip check --system
RUN useradd --create-home --uid 10001 setu && mkdir -p /app/.cache /app/artifacts/indexes && chown -R setu:setu /app
COPY --chown=setu:setu src ./src
COPY --chown=setu:setu configs ./configs
COPY --chown=setu:setu data ./data
COPY --chown=setu:setu artifacts/reports ./artifacts/reports
COPY --chown=setu:setu scripts ./scripts
COPY --chown=setu:setu alembic ./alembic
COPY --chown=setu:setu alembic.ini ./
COPY --from=web --chown=setu:setu /web/dist ./web/dist
USER setu
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=5s --start-period=120s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/ready', timeout=4)"
CMD ["python", "-m", "uvicorn", "setu.api:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-access-log"]
