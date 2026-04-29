"""Tool: search — semantic search over podcast knowledge units."""

from ..app import mcp_app
from ..api_client import get_client, proxy_response
from ..logger import logger


@mcp_app.tool()
def search(
    query: str,
    speaker: str | None = None,
    episode_id: str | None = None,
    platform: str | None = None,
    type: str | None = None,
    tag: str | None = None,
    published_after: str | None = None,
    published_before: str | None = None,
    limit: int = 5,
    compact: bool = False,
    offset: int = 0,
) -> str:
    """Semantic search over podcast knowledge units.

    Args:
        query: Natural language search query.
        speaker: Filter by speaker name.
        episode_id: Filter by episode ID (e.g. ep054).
        platform: Filter by platform (e.g. lenny_podcast).
        type: Filter by unit type. One of: argument, support-evidence, support-example, support-anecdote, support-quote, background, question.
        tag: Filter by tag prefix (e.g. "growth/" matches all growth tags).
        published_after: Only episodes published on or after this ISO date (e.g. 2023-01-01).
        published_before: Only episodes published on or before this ISO date.
        limit: Max results to return (default 5).
        compact: If true, return preview-only results — content_preview instead of full content, no source/parent_id/sibling_id, slim episode (default false).
        offset: Skip first N results for pagination (default 0).
    """
    logger.info("search | query=%r limit=%d", query[:80], limit)

    params: dict = {"query": query, "limit": limit, "offset": offset, "compact": compact}
    for key, val in [
        ("speaker", speaker), ("episode_id", episode_id), ("platform", platform),
        ("type", type), ("tag", tag),
        ("published_after", published_after), ("published_before", published_before),
    ]:
        if val is not None:
            params[key] = val

    resp = get_client().get("/search", params=params)
    return proxy_response(resp)
