import os
import logfire

from pydantic_ai_spikes.ai_extract_info.base import OTEL_EXPORTER_OTLP_ENDPOINT


def setup_telemetry():
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = OTEL_EXPORTER_OTLP_ENDPOINT

    logfire.configure(send_to_logfire=False)
    logfire.instrument_pydantic_ai()
    logfire.instrument_httpx(capture_all=True)
