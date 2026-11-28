"""Instrumentación local con OpenTelemetry (trazas de ejecución, no IAST).

Si TRACE_FILE está definido, cada span se escribe como una línea JSON en ese archivo.
"""
import atexit

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

tracer = trace.get_tracer("api-recursos")
_configurado = False


def configurar(app, trace_file: str | None) -> None:
    global _configurado
    if not trace_file or _configurado:
        return
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    provider = TracerProvider(resource=Resource.create({"service.name": "api-recursos"}))
    salida = open(trace_file, "a", encoding="utf-8")  # se mantiene abierto mientras viva el proceso
    atexit.register(salida.close)
    provider.add_span_processor(SimpleSpanProcessor(
        ConsoleSpanExporter(out=salida, formatter=lambda s: s.to_json(indent=None) + "\n")))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app, tracer_provider=provider, excluded_urls="salud")
    _configurado = True
