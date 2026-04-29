"""Shared HTTP client for calling the Spink REST API."""

import json

import httpx

from .config import API_BASE_URL
from .logger import logger

# Long timeout — search calls can be slow on the API side.
_TIMEOUT = httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=10.0)

_client: httpx.Client | None = None


def get_client() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(base_url=API_BASE_URL, timeout=_TIMEOUT)
        logger.info("API client ready — base_url=%s", API_BASE_URL)
    return _client


def proxy_response(resp: httpx.Response) -> str:
    """Return response text on success, or a JSON ``{"error": ...}`` string on 4xx/5xx."""
    if resp.status_code < 400:
        return resp.text
    try:
        detail = resp.json().get("detail", resp.text)
    except Exception:
        detail = resp.text
    return json.dumps({"error": detail})
