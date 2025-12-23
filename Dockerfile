# ----------------------------------------------------------------------------------
# Stage 1: depedencies (Builds a virtual environment with all runtime packages)
# ----------------------------------------------------------------------------------
ARG UV_VERSION=0.9
# variable expansion is not supported for --from, so use it as separate stage
FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv-source

FROM python:3.13-slim-trixie AS depedencies

COPY --from=uv-source /uv /uvx /bin/

WORKDIR /app
COPY pyproject.toml uv.lock* ./ 

# Install everything into /app/.venv
RUN uv sync --frozen --no-dev --no-install-project && \
	# Clean up cache and temporary files to reduce layer size
	rm -rf /root/.cache/uv

# ----------------------------------------------------------------------------------
# Stage 2: development (dev+prod depedencies and tests)
# ----------------------------------------------------------------------------------
FROM python:3.13-slim-trixie AS development

# Copy uv binary
COPY --from=uv-source /uv /uvx /bin/

ENV PATH="/app/.venv/bin:$PATH"

WORKDIR /app
COPY pyproject.toml uv.lock* ./ 

# Install all depedencies
RUN uv sync --no-install-project

COPY src src
COPY alembic.ini alembic.ini
COPY infra/database/alembic alembic
COPY main.py main.py

ENTRYPOINT ["python", "main.py"]

# ----------------------------------------------------------------------------------
# Stage 3: production (minimal image, only prod depedencies)
# ----------------------------------------------------------------------------------
FROM python:3.13-slim-trixie AS production

ENV PATH="/app/.venv/bin:$PATH"

# Copy venv
COPY --from=depedencies /app/.venv /app/.venv

WORKDIR /app

COPY src src
COPY alembic.ini alembic.ini
COPY infra/database/alembic alembic
COPY main.py main.py

ENTRYPOINT ["python", "main.py"]

