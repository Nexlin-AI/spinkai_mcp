"""Tool: discover — list available episodes or speakers."""

from ..app import mcp_app
from ..api_client import get_client, proxy_response
from ..logger import logger


@mcp_app.tool()
def discover(
    list: str,
    platform: str | None = None,
    speaker: str | None = None,
    tag: str | None = None,
    published_after: str | None = None,
    published_before: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> str:
    """Discover available episodes or speakers in the knowledge base.

    Args:
        list: What to list — "episodes" or "speakers".
        platform: Filter by platform.
        speaker: Filter by speaker name.
        tag: Filter by tag substring (e.g. "growth" matches any tag containing "growth").
        published_after: Only episodes published on or after this ISO date.
        published_before: Only episodes published on or before this ISO date.
        limit: Max items to return (default 20).
        offset: Skip first N items for pagination (default 0).
    """
    logger.info("discover | list=%s limit=%d", list, limit)

    params: dict = {"list": list, "limit": limit, "offset": offset}
    for key, val in [
        ("platform", platform), ("speaker", speaker), ("tag", tag),
        ("published_after", published_after), ("published_before", published_before),
    ]:
        if val is not None:
            params[key] = val

    resp = get_client().get("/discover", params=params)
    return proxy_response(resp)
