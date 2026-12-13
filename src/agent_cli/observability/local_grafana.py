import logging
import sys

from . import grafana_datasources

logger = logging.getLogger(__name__)

GRAFANA_URL = "http://host.docker.internal:3000"

def setup():
    client = grafana_datasources.GrafanaDatasourceClient(GRAFANA_URL, username="admin", password="admin")

    # List all datasources; skip Grafana setup if it isn't running
    try:
        datasources = client.list_datasources()
    except OSError as exc:  # urllib.error.URLError, timeouts, etc.
        print(f"warning: Grafana unavailable at {GRAFANA_URL} ({exc}); skipping datasource setup",
              file=sys.stderr)
        return
    logger.info("Existing datasources: " + ", ".join(ds["name"] for ds in datasources))
    if not any(ds["type"] == "loki" for ds in datasources):
        loki_ds = client.create_datasource({
            "name": "loki",
            "type": "loki",
            "url": "http://localhost:3100",
            "access": "proxy"})
        logger.info(f"Created datasource 'loki' with UID {loki_ds['datasource']['uid']}")
    if not any(ds["type"] == "tempo" for ds in datasources):
        tempo_ds = client.create_datasource({
            "name": "tempo",
            "type": "tempo",
            "url": "http://localhost:3200",
            "access": "proxy"})
        logger.info(f"Created datasource 'tempo' with UID {tempo_ds['datasource']['uid']}")
