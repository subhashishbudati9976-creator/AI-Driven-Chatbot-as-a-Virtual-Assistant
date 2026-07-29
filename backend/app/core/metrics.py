from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.core.config import settings


def setup_metrics(app: FastAPI) -> None:
    """
    Instrument the FastAPI app with Prometheus metrics exporter.
    Exposes metrics at /metrics endpoint for Prometheus scrapers.
    """
    if settings.PROMETHEUS_METRICS_ENABLED:
        instrumentator = Instrumentator(
            should_group_status_codes=False,
            should_ignore_untemplated=True,
            should_respect_env_var=True,
        )
        instrumentator.instrument(app).expose(app, endpoint="/metrics")
