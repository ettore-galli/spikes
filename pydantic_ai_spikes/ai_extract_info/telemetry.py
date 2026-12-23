import os
import logfire

from pydantic_ai_spikes.ai_extract_info.base import (
    OTEL_EXPORTER_OTLP_ENDPOINT,
    OTEL_LOGS_EXPORTER,
    OTEL_METRICS_EXPORTER,
    OTEL_SDK_DISABLED,
    OTEL_TRACES_EXPORTER,
)


def setup_telemetry():
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = OTEL_EXPORTER_OTLP_ENDPOINT
    os.environ["OTEL_SDK_DISABLED"] = OTEL_SDK_DISABLED
    os.environ["OTEL_TRACES_EXPORTER"] = OTEL_TRACES_EXPORTER
    os.environ["OTEL_METRICS_EXPORTER"] = OTEL_METRICS_EXPORTER
    os.environ["OTEL_LOGS_EXPORTER"] = OTEL_LOGS_EXPORTER

    logfire.configure(send_to_logfire=False)
    logfire.instrument_pydantic_ai()
    logfire.instrument_httpx(capture_all=True)
