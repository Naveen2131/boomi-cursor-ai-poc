"""Boomi Platform API client for Phase 2 integration."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import requests
from requests.auth import HTTPBasicAuth

DEFAULT_BASE_URL = "https://api.boomi.com/api/rest/v1"
COMPONENT_ID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)


class BoomiApiError(Exception):
    """Raised when a Boomi Platform API call fails."""


@dataclass(frozen=True)
class BoomiConfig:
    account_id: str
    api_username: str
    api_token: str
    base_url: str = DEFAULT_BASE_URL
    export_dir: Path | None = None

    @property
    def auth(self) -> HTTPBasicAuth:
        username = self.api_username
        if not username.startswith("BOOMI_TOKEN."):
            username = f"BOOMI_TOKEN.{username}"
        return HTTPBasicAuth(username, self.api_token)

    def component_url(self, component_id: str, version: str | None = None) -> str:
        component_ref = component_id
        if version:
            component_ref = f"{component_id}~{version}"
        return f"{self.base_url.rstrip('/')}/{self.account_id}/Component/{component_ref}"


def _require(value: str | None, name: str) -> str:
    if not value or not value.strip():
        raise BoomiApiError(
            f"Missing {name}. Copy .env.example to .env and set your Boomi credentials."
        )
    return value.strip()


def load_config(env_path: Path | None = None) -> BoomiConfig:
    """Load Boomi API config from environment (.env loaded by caller)."""
    repo_root = Path(__file__).resolve().parent.parent
    export_dir = os.getenv("BOOMI_EXPORT_DIR", "exports")
    return BoomiConfig(
        account_id=_require(os.getenv("BOOMI_ACCOUNT_ID"), "BOOMI_ACCOUNT_ID"),
        api_username=_require(os.getenv("BOOMI_API_USERNAME"), "BOOMI_API_USERNAME"),
        api_token=_require(os.getenv("BOOMI_API_TOKEN"), "BOOMI_API_TOKEN"),
        base_url=os.getenv("BOOMI_API_BASE_URL", DEFAULT_BASE_URL).strip(),
        export_dir=repo_root / export_dir,
    )


def validate_component_id(component_id: str) -> str:
    component_id = component_id.strip()
    if not COMPONENT_ID_PATTERN.match(component_id):
        raise BoomiApiError(
            f"Invalid component ID format: {component_id!r}. "
            "Expected a UUID from Boomi Revision History."
        )
    return component_id


def fetch_component_xml(
    config: BoomiConfig,
    component_id: str,
    *,
    version: str | None = None,
    timeout: int = 60,
) -> str:
    """Download component XML from the Boomi Platform API."""
    component_id = validate_component_id(component_id)
    url = config.component_url(component_id, version)

    try:
        response = requests.get(
            url,
            auth=config.auth,
            headers={"Accept": "application/xml"},
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise BoomiApiError(f"Network error calling Boomi API: {exc}") from exc

    if response.status_code == 401:
        raise BoomiApiError(
            "Authentication failed (401). Check BOOMI_API_USERNAME and BOOMI_API_TOKEN."
        )
    if response.status_code == 403:
        raise BoomiApiError(
            "Access denied (403). Ensure your user has API Access privilege enabled."
        )
    if response.status_code == 404:
        raise BoomiApiError(
            f"Component not found (404): {component_id}. "
            "Verify account ID and component ID in Boomi Revision History."
        )
    if not response.ok:
        raise BoomiApiError(
            f"Boomi API error {response.status_code}: {response.text[:500]}"
        )

    return response.text


def component_name_from_xml(xml_text: str, fallback: str) -> str:
    """Extract component name attribute from Boomi Component XML."""
    match = re.search(r'<(?:bns:)?Component\b[^>]*\bname="([^"]+)"', xml_text)
    if match:
        return re.sub(r"[^\w\-.]+", "_", match.group(1)).strip("_") or fallback
    return fallback


def save_component_xml(
    config: BoomiConfig,
    component_id: str,
    xml_text: str,
    *,
    suffix: str = "component",
) -> Path:
    """Save fetched XML to the export directory (gitignored)."""
    export_dir = config.export_dir or Path("exports")
    export_dir.mkdir(parents=True, exist_ok=True)

    name = component_name_from_xml(xml_text, component_id[:8])
    filename = f"{name}__{suffix}__{component_id}.xml"
    out_path = export_dir / filename
    out_path.write_text(xml_text, encoding="utf-8")
    return out_path
