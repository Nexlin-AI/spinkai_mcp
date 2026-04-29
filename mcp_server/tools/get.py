"""Tool: get — retrieve a unit, transcript, or episode by ID.

ID prefix determines what is returned:

    unit_*  → units collection   (full unit data, optional children)
    tx_*    → transcripts collection (episode metadata; transcript text
              included only when ``include_transcript=True``)
    ep*     → transcripts + units  (episode metadata + topic outline)
    other   → units if a point exists with this payload id (e.g. claim_*)

Every unit includes ``direct_children_count``.
Check this before requesting children to avoid unnecessary queries.
"""

from ..app import mcp_app
from ..api_client import get_client, proxy_response
from ..logger import logger


@mcp_app.tool()
def get(
    id: str,
    include_children: bool = False,
    include_transcript: bool = False,
    depth: int = 1,
) -> str:
    """Retrieve a unit, transcript, or episode by ID.

    The id prefix determines what is returned:
      - unit_*  → full unit data from the units collection.
      - tx_*    → episode metadata from the transcripts collection.
      - ep*     → episode metadata + topic outline built from units.
      - Other strings → if a units record exists with this exact ``id`` payload field
        (e.g. ``claim_ep088_1-1-1``), it is treated as a unit lookup.

    Every unit response includes ``direct_children_count``.  Use this to
    decide whether to drill down — if 0, there are no children to fetch.

    Episode outline (``ep*`` + ``include_children=true``) returns topic-level
    units with ``direct_children_count``, similar to a table of contents
    with section headings and how many sub-points each has.  To expand a
    topic, call ``get(id="claim_X_1", include_children=true)``.

    Args:
        id: Record identifier (e.g. unit_ep054_1-3-2, claim_ep088_1-1-1, tx_ep054, ep054).
        include_children: For units, return direct children (skipped if
            direct_children_count is 0).  For episodes, return the topic outline.
        include_transcript: **DO NOT set this to true unless the user explicitly
            asks for the raw/full transcript text.** The transcript body is very
            large and expensive to return. Only set ``include_transcript=True``
            when the user's request specifically asks for the full transcript.
        depth: Levels of children to traverse (default 1). Each level
            recursively fetches direct children of the previous level.
    """
    logger.info("get | id=%s", id)

    resp = get_client().get(
        f"/get/{id}",
        params={
            "include_children": include_children,
            "include_transcript": include_transcript,
            "depth": depth,
        },
    )
    return proxy_response(resp)
