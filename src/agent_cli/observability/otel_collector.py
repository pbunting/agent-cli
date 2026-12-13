import logging

from opentelemetry import trace
from opentelemetry._logs import set_logger_provider
from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk._logs import LoggerProvider
from opentelemetry.instrumentation.logging.handler import LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.sdk.resources import Resource

_OTelCollectorSingleton = None
_Tracer = None

def init_otel_collector(host: str, port: int, insecure: bool, service_name: str):
    global _OTelCollectorSingleton
    global _Tracer
    if _OTelCollectorSingleton is None:
        _OTelCollectorSingleton = OTelCollector(host, port, insecure, service_name, "instance-1")
        _Tracer = trace.get_tracer(service_name)

def get_logger_providers():
    global _OTelCollectorSingleton
    if _OTelCollectorSingleton is None:
        raise RuntimeError("OTelCollector not initialized. Call init_otel_collector first.")

    return _OTelCollectorSingleton._logger_provider, _OTelCollectorSingleton._trace_provider, _Tracer

class NoOpTracer:
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    def start_as_current_span(self, name):
        return self

def get_tracer():
    global _Tracer
    if _Tracer is None:
        return NoOpTracer()
    else:
        return _Tracer

class OTelCollector:

    def __init__(self, otel_collector_host: str, otel_collector_port: int, insecure: bool, service_name: str, service_instance_id: str):
        self.otel_collector_host = otel_collector_host
        self.otel_collector_port = otel_collector_port
        self.insecure = insecure
        self.service_name = service_name
        self.service_instance_id = service_instance_id
        # Configure OTLP exporter to send logs to the collector
        scheme = "http" if insecure else "https"
        base_url = f"{scheme}://{otel_collector_host}:{otel_collector_port}"
        self.exporter = OTLPLogExporter(endpoint=f"{base_url}/v1/logs")
        self.span_exporter = OTLPSpanExporter(endpoint=f"{base_url}/v1/traces")
        self._logger_provider = LoggerProvider(
            resource=Resource.create(
                {
                    "service.name": self.service_name,
                    "service.instance.id": self.service_instance_id,
                }
            ),
        )
        set_logger_provider(self._logger_provider)
        # Add batch processor for efficient log handling
        self._logger_provider.add_log_record_processor(BatchLogRecordProcessor(self.exporter))
        
        # Create and attach an OpenTelemetry handler to the Python root logger
        handler = LoggingHandler(level=logging.NOTSET, logger_provider=self._logger_provider)
        logging.getLogger().addHandler(handler)

        # Surface exporter failures locally; otherwise they only go to the OTel handler above.
        stderr_handler = logging.StreamHandler()
        stderr_handler.setLevel(logging.WARNING)
        logging.getLogger().addHandler(stderr_handler)

        self._trace_provider = TracerProvider(
            resource=Resource.create(
                {
                    "service.name": self.service_name,
                    "service.instance.id": self.service_instance_id,
                }
            )
        )
        trace.set_tracer_provider(self._trace_provider)

        self._trace_provider.add_span_processor(BatchSpanProcessor(self.span_exporter))


