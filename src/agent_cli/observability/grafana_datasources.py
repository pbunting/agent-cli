"""
Grafana datasource management via the Grafana HTTP API (/api/datasources).

Usage:
    client = GrafanaDatasourceClient("http://localhost:3000", username="admin", password="admin")

    # List all datasources
    datasources = client.list_datasources()

    # Create a new datasource
    ds = client.create_datasource({
        "name": "my-prometheus",
        "type": "prometheus",
        "url": "http://localhost:9090",
        "access": "proxy",
        "isDefault": False,
    })

    # Get a datasource by UID
    ds = client.get_datasource_by_uid("abc123")

    # Delete a datasource by UID
    client.delete_datasource_by_uid("abc123")
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from base64 import b64encode
from typing import Any


class GrafanaDatasourceError(Exception):
    """Raised when the Grafana API returns an error response."""

    def __init__(self, status: int, message: str) -> None:
        self.status = status
        super().__init__(f"Grafana API error {status}: {message}")


class GrafanaDatasourceClient:
    """Client for managing Grafana datasources via the HTTP API."""

    def __init__(
        self,
        base_url: str,
        *,
        username: str | None = None,
        password: str | None = None,
        token: str | None = None,
        timeout: float = 5.0,
    ) -> None:
        """
        Args:
            base_url: Grafana root URL, e.g. "http://localhost:3000".
            username: Basic-auth username (used when token is not provided).
            password: Basic-auth password (used when token is not provided).
            token: Service account or API token (takes precedence over basic auth).
            timeout: Seconds to wait for Grafana to connect and respond to each request.
        """
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout
        if token:
            self._auth_header = f"Bearer {token}"
        elif username and password is not None:
            credentials = b64encode(f"{username}:{password}".encode()).decode()
            self._auth_header = f"Basic {credentials}"
        else:
            raise ValueError("Provide either a token or both username and password.")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self._base_url}{path}"
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self._auth_header,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            message = exc.read().decode(errors="replace")
            raise GrafanaDatasourceError(exc.code, message) from exc

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def list_datasources(self) -> list[dict[str, Any]]:
        """Return all configured datasources."""
        return self._request("GET", "/api/datasources")

    def get_datasource_by_uid(self, uid: str) -> dict[str, Any]:
        """Fetch a single datasource by its UID."""
        return self._request("GET", f"/api/datasources/uid/{uid}")

    def get_datasource_by_name(self, name: str) -> dict[str, Any]:
        """Fetch a single datasource by its name."""
        encoded = urllib.parse.quote(name, safe="")
        return self._request("GET", f"/api/datasources/name/{encoded}")

    def create_datasource(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Create a new datasource.

        Required fields in payload:
            name (str):   Unique display name.
            type (str):   Plugin type, e.g. "prometheus", "loki", "tempo".
            url  (str):   URL the Grafana backend will connect to.
            access (str): "proxy" (recommended) or "direct".

        Returns the created datasource object.
        """
        return self._request("POST", "/api/datasources", payload)

    def update_datasource(self, uid: str, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Update an existing datasource identified by UID.

        The payload should be the full datasource object (merge changes before
        calling this method).
        """
        return self._request("PUT", f"/api/datasources/uid/{uid}", payload)

    def delete_datasource_by_uid(self, uid: str) -> dict[str, Any]:
        """Delete a datasource by its UID. Returns the deletion confirmation message."""
        return self._request("DELETE", f"/api/datasources/uid/{uid}")


