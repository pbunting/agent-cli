import logging
from agent_cli.cli import CLI

import agent_cli.observability.local_grafana as local_grafana
from agent_cli.observability.otel_collector import init_otel_collector, get_logger_providers, get_tracer


def main() -> None:

    # Initialize OpenTelemetry collector and get providers
    init_otel_collector("host.docker.internal", 4318, True, __name__)
    logger_provider, trace_provider, tracer = get_logger_providers()
    local_grafana.setup()

    with get_tracer().start_as_current_span("harness_main") as span:
        # Standard Python logger setup
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.DEBUG)

        print(CLI().args)
        logger.info(f"Command line arguments: {CLI().args}")  
