# =============================================================================
# Dockerfile — FastAPI Backend (AI Virtual Assistant Chatbot)
# =============================================================================
# This Dockerfile uses a TWO-STAGE build strategy:
#
#   Stage 1  "builder"  →  installs all Python dependencies into a virtual env
#   Stage 2  "runtime"  →  copies only the venv + app code into a clean image
#
# Why two stages?
#   The builder stage needs build tools (compilers, headers) that are NOT needed
#   at runtime. By copying only the built artifacts into a fresh base image we
#   eliminate those tools from the final image, which:
#     • shrinks the image size significantly
#     • reduces the attack surface (fewer binaries = fewer CVEs)
# =============================================================================


# -----------------------------------------------------------------------------
# STAGE 1 — builder
# Install Python dependencies into an isolated virtual environment.
# -----------------------------------------------------------------------------

# FROM  —  Selects the base image for this stage.
#   python:3.11-slim  →  Official Python 3.11 image based on Debian "slim"
#                        (no extras like gcc, make, etc. unless we add them).
#   AS builder        →  Names this stage "builder" so Stage 2 can reference it.
FROM python:3.11-slim AS builder

# WORKDIR  —  Sets (and creates if absent) /app as the current working directory
#             for all subsequent RUN, COPY, ADD, CMD, and ENTRYPOINT instructions.
#             Think of it as `cd /app` that persists across every layer.
WORKDIR /app

# ENV  —  Sets environment variables that are available during the build AND at
#         container runtime.
#
#   PYTHONDONTWRITEBYTECODE=1  →  Stops Python from writing .pyc / __pycache__
#                                 files to disk (cleaner image, no stale bytecode).
#   PYTHONUNBUFFERED=1         →  Forces stdout/stderr to flush immediately;
#                                 critical for seeing real-time logs in Docker.
#   PIP_NO_CACHE_DIR=1         →  Tells pip NOT to cache downloaded wheels/sdists
#                                 inside the image layer (reduces image size).
#   PIP_DISABLE_PIP_VERSION_CHECK=1  →  Suppresses the "new pip version" banner
#                                       so build output stays clean.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# RUN  —  Executes a shell command in a new image layer.
#   We create an isolated Python virtual environment at /opt/venv.
#   Using a venv inside Docker (even though the container is already isolated)
#   is a best practice because it keeps the global Python interpreter clean and
#   makes the copy-to-runtime-stage trivial.
RUN python -m venv /opt/venv

# ENV  —  Prepend the venv's bin directory to PATH so that every subsequent
#         RUN, CMD, and ENTRYPOINT automatically uses the venv's python/pip
#         without needing to activate it explicitly.
ENV PATH="/opt/venv/bin:$PATH"

# COPY  —  Copies files FROM the Docker build context (your host machine) INTO
#           the image filesystem.
#   We copy ONLY requirements.txt first (before the rest of the source code).
#   This is the "dependency caching trick":
#     Docker builds images layer by layer.  If requirements.txt has NOT changed,
#     Docker reuses the cached layer that contains the installed packages and
#     skips the expensive `pip install` step entirely.  Only when requirements.txt
#     changes does Docker re-run the pip install layer.
COPY requirements.txt .

# RUN  —  Install all Python packages listed in requirements.txt into /opt/venv.
#   --no-cache-dir  →  Same as PIP_NO_CACHE_DIR; double-ensures no caching.
RUN pip install --no-cache-dir -r requirements.txt


# -----------------------------------------------------------------------------
# STAGE 2 — runtime
# Assemble the final, lean production image.
# -----------------------------------------------------------------------------

# FROM  —  Start from a FRESH copy of python:3.11-slim.
#   This new layer has NO build tools and NO intermediate files from Stage 1.
#   Only what we explicitly COPY in will be present.
FROM python:3.11-slim AS runtime

# LABEL  —  Adds key-value metadata to the image (shows up in `docker inspect`).
#            Useful for CI pipelines, image registries, and auditing.
LABEL maintainer="AI Chatbot DevOps Team" \
      version="1.0.0" \
      description="FastAPI backend for AI-Driven Virtual Assistant Chatbot"

# WORKDIR  —  Set the working directory in the runtime image.
WORKDIR /app

# ENV  —  Carry over the same Python flags to the runtime image.
#         PYTHONPATH=/app  →  Tells Python to look for modules starting from /app,
#                             so `from app.core.config import settings` resolves correctly.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH="/opt/venv/bin:$PATH"

# RUN  —  Install ONLY the runtime system dependencies we actually need.
#   curl  →  Used by the HEALTHCHECK instruction below to probe the /api/health endpoint.
#   --no-install-recommends  →  Prevents apt from pulling in suggested/recommended
#                                packages, keeping the image as slim as possible.
#   rm -rf /var/lib/apt/lists/*  →  Deletes the apt package index cache that was
#                                   downloaded during `apt-get update`.  This shrinks
#                                   the layer because those index files are large and
#                                   not needed after installation.
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# COPY --from=builder  —  Copy artifacts FROM the named "builder" stage.
#   /opt/venv  →  The fully-installed virtual environment with all Python packages.
#   We copy it into the exact same path (/opt/venv) so our PATH variable still works.
COPY --from=builder /opt/venv /opt/venv

# COPY  —  Copy the FastAPI application source code from the host into the image.
#   The first `.` is the build context root (./backend on the host).
#   The second `.` is the WORKDIR (/app inside the image).
#   Because .dockerignore excludes __pycache__, .env, *.db, etc., only clean
#   source files are copied.
COPY . .

# RUN  —  Security hardening: create a dedicated non-root user "appuser".
#   useradd -m -u 1000 appuser  →  -m creates a home dir, -u 1000 sets UID
#   mkdir -p /app/data          →  create the directory where SQLite DB is stored
#   chown -R appuser:appuser /app  →  give the non-root user ownership of /app
#
#   Running as root inside a container is dangerous: if an attacker escapes the
#   container they land as root on the host.  Non-root containers are a standard
#   security requirement in production and Kubernetes environments.
RUN useradd -m -u 1000 appuser \
    && mkdir -p /app/data \
    && chown -R appuser:appuser /app

# USER  —  Switch from root (default) to our non-root "appuser" for all subsequent
#           RUN, CMD, and ENTRYPOINT instructions and at container runtime.
USER appuser

# EXPOSE  —  Documents that the container listens on port 8000 at runtime.
#             This is INFORMATIONAL only; it does NOT publish the port to the host.
#             Actual publishing is done via -p / ports: in docker-compose.
EXPOSE 8000

# HEALTHCHECK  —  Instructs Docker's container runtime to periodically probe
#                 the running container to determine if it is healthy.
#
#   --interval=30s    →  Run the check every 30 seconds.
#   --timeout=5s      →  If the check takes longer than 5s, consider it failed.
#   --start-period=15s →  Give the container 15s to start up before health checks
#                          begin (avoids false "unhealthy" status during boot).
#   --retries=3       →  The container is marked "unhealthy" only after 3
#                          consecutive failures (prevents flapping).
#   CMD curl -f ...   →  -f makes curl return a non-zero exit code on HTTP errors
#                          (4xx, 5xx).  A zero exit = healthy; non-zero = unhealthy.
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || exit 1

# CMD  —  Defines the DEFAULT command to run when the container starts.
#   We use the JSON (exec) form ["executable", "arg1", ...] instead of shell form
#   ("executable arg1") because exec form:
#     • Runs the process DIRECTLY (no /bin/sh wrapper), so it receives signals
#       (SIGTERM, SIGINT) correctly — critical for graceful shutdown.
#     • Is unambiguous about how arguments are parsed.
#
#   uvicorn app.main:app  →  Launch the ASGI server pointing at the FastAPI `app`
#                             object inside app/main.py.
#   --host 0.0.0.0        →  Bind to ALL network interfaces inside the container
#                             so Docker's internal network can reach it.
#   --port 8000           →  Listen on port 8000.
#   --workers 2           →  Run 2 worker processes for better CPU utilisation
#                             (use 1 worker when using --reload in development).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
