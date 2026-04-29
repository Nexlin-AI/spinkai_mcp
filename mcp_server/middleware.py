"""
Middleware layer for the MCP server.

Add authentication, rate limiting, request logging, or other
cross-cutting concerns here. Each middleware is a callable that
wraps a tool function.
"""

import time
from functools import wraps
from typing import Callable

from .logger import logger


# ── Request logging middleware ────────────────────────────────────────────

def log_request(fn: Callable) -> Callable:
    """Log every tool call with timing."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        tool_name = fn.__name__
        logger.info("middleware | %s called with %s", tool_name, _summarize_kwargs(kwargs))
        try:
            result = fn(*args, **kwargs)
            elapsed = (time.perf_counter() - start) * 1000
            logger.info("middleware | %s completed in %.1fms", tool_name, elapsed)
            return result
        except Exception as exc:
            elapsed = (time.perf_counter() - start) * 1000
            logger.exception("middleware | %s failed after %.1fms: %s", tool_name, elapsed, exc)
            raise
    return wrapper


# ── Auth middleware (placeholder) ─────────────────────────────────────────

def require_auth(fn: Callable) -> Callable:
    """Placeholder for API key / token authentication.

    To enable, implement the check below and add to MIDDLEWARE list.
    The auth token could come from:
      - MCP request headers (for HTTP transport)
      - Environment variable
      - A shared secret in config.yml
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # TODO: Implement auth check
        # Example:
        #   token = get_request_token()
        #   if token != expected_token:
        #       return error_json("Unauthorized")
        return fn(*args, **kwargs)
    return wrapper


# ── Rate limit middleware (placeholder) ───────────────────────────────────

def rate_limit(fn: Callable) -> Callable:
    """Placeholder for rate limiting.

    To enable, implement a token bucket or sliding window and add to MIDDLEWARE list.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        # TODO: Implement rate limiting
        return fn(*args, **kwargs)
    return wrapper


# ── Middleware registry ───────────────────────────────────────────────────

MIDDLEWARE: list[Callable] = [
    log_request,
    # require_auth,   # uncomment when auth is implemented
    # rate_limit,     # uncomment when rate limiting is implemented
]


def apply_middleware(mcp_app) -> None:
    """Wrap all registered MCP tools with the middleware stack.

    Call this after all tools are registered but before the server starts.
    """
    tool_manager = mcp_app._tool_manager
    for name, tool in tool_manager._tools.items():
        original_fn = tool.fn
        wrapped = original_fn
        for mw in reversed(MIDDLEWARE):
            wrapped = mw(wrapped)
        tool.fn = wrapped
        logger.debug("middleware | applied %d middleware(s) to tool '%s'",
                      len(MIDDLEWARE), name)

    logger.info("middleware | %d middleware(s) applied to %d tool(s)",
                len(MIDDLEWARE), len(tool_manager._tools))


# ── Helpers ──────────────────────────────────────────────────────────────

def _summarize_kwargs(kwargs: dict) -> str:
    parts = []
    for k, v in kwargs.items():
        if v is None:
            continue
        val = repr(v) if isinstance(v, str) else str(v)
        if len(val) > 60:
            val = val[:57] + "..."
        parts.append(f"{k}={val}")
    return ", ".join(parts) or "(no args)"
