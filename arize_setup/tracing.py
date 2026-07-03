import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from openinference.instrumentation.langchain import LangChainInstrumentor


def _resolve_otlp_endpoint() -> str:
    """Returns ARIZE_OTLP_ENDPOINT if set, otherwise the default app.arize.com endpoint."""
    if direct := os.environ.get("ARIZE_OTLP_ENDPOINT"):
        return direct.rstrip("/")
    return "https://otlp.arize.com"


_initialized = False


def setup_arize_tracing(model_id: str = "product-spec-review") -> None:
    """
    Initialize Arize AX tracing via OTLP + LangGraph auto-instrumentation.

    Required env vars: ARIZE_API_KEY, ARIZE_SPACE_ID
    Optional: ARIZE_OTLP_ENDPOINT (paste from Arize UI)
    Safe to call multiple times — no-ops after the first call.
    """
    global _initialized
    if _initialized:
        print("Tracing already initialized.")
        return

    space_id = os.environ["ARIZE_SPACE_ID"]
    api_key = os.environ["ARIZE_API_KEY"]
    endpoint = _resolve_otlp_endpoint()

    print(f"Arize OTLP endpoint: {endpoint}")

    exporter = OTLPSpanExporter(
        endpoint=endpoint,
        headers={"space_id": space_id, "api_key": api_key},
    )

    resource = Resource.create({"model_id": model_id, "model_version": "1.0"})
    provider = TracerProvider(resource=resource)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    LangChainInstrumentor().instrument(tracer_provider=provider)
    _initialized = True
