# mailflow-mcp, run as a sidecar next to MailFlow.
# Multi-stage: uv resolves the locked dependencies into a venv; the runtime image ships only the
# venv and server.py (no uv).

FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS builder
# The image's own CPython, never a downloaded one, so the venv points at /usr/local/bin/python3.13,
# which the runtime image has too.
ENV UV_PYTHON_PREFERENCE=only-system \
    UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY app/pyproject.toml app/uv.lock ./
RUN uv sync --frozen --no-dev

FROM python:3.13-slim-bookworm
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY app/server.py app/mailflow.svg ./
ENV PATH="/app/.venv/bin:$PATH" MCP_PORT=8082
# No root inside the container. /data holds the sign-in's logins; a new volume takes over its owner.
RUN mkdir /data && chown 65534:65534 /data
VOLUME /data
USER 65534:65534
EXPOSE 8082
HEALTHCHECK --interval=60s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8082/health', timeout=4).status == 200 else 1)"
# All configuration is via environment variables (README).
CMD ["python", "server.py"]
