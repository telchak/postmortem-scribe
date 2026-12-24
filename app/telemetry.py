"""Export this agent's OpenTelemetry spans to an OTLP backend.

Called once at process startup, before the first model call. Configuration is
environment-driven so the same image runs against any backend:

    OTLP_ENDPOINT   base URL of the backend's OTLP/HTTP intake
    OTLP_HEADERS    comma-separated key=value auth headers for that backend

Never raises: losing telemetry is bad, an agent that crash-loops because of its
telemetry wiring is worse.
"""

import logging
import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

log = logging.getLogger("telemetry")
_configured = False


def _parse_headers(raw: str) -> dict[str, str]:
    """`key=value,key2=value2` into a dict, tolerating spaces around the parts."""
    headers = {}
    for pair in raw.split(","):
        key, sep, value = pair.partition("=")
        if sep and key.strip():
            headers[key.strip()] = value.strip()
    return headers


def setup_telemetry(*, agent_name: str) -> bool:
    """Send spans to the OTLP backend named in the environment.

    Returns True when an exporter was installed, False when the agent should
    run without one. Safe to call when nothing is configured.
    """
    global _configured
    if _configured:  # a second exporter would ship every span twice
        return True
    endpoint = os.environ.get("OTLP_ENDPOINT", "").strip().rstrip("/")
    if not endpoint:
        log.info("OTLP_ENDPOINT not set: running without OTLP export")
        return False
    try:
        resource = Resource.create(
            {
                "service.name": agent_name,
                "deployment.environment.name": os.environ.get("DEPLOYMENT_ENV", "dev"),
            }
        )
        processor = BatchSpanProcessor(
            OTLPSpanExporter(
                endpoint=f"{endpoint}/v1/traces",
                # Headers go in the constructor, not OTEL_EXPORTER_OTLP_HEADERS:
                # the platform's own instrumentation overrides the env var.
                headers=_parse_headers(os.environ.get("OTLP_HEADERS", "")),
            )
        )
        provider = trace.get_tracer_provider()
        if isinstance(provider, TracerProvider):
            # Someone was here first (ADK's dev server, a test): add a
            # destination to their provider. set_tracer_provider would be a
            # silent no-op and we would export nothing.
            provider.add_span_processor(processor)
        else:
            provider = TracerProvider(resource=resource)
            provider.add_span_processor(processor)
            trace.set_tracer_provider(provider)
    except Exception as exc:  # telemetry must never break the agent
        log.warning("OTLP export not configured: %s", exc)
        return False
    _configured = True
    log.info("OTLP export configured for %s -> %s", agent_name, endpoint)
    return True
