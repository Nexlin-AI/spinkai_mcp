"""
MCP server entry point.

Usage:
    python -m mcp_server
"""

import uvicorn

from .app import mcp_app
from .config import MCP_HOST, MCP_PORT
from .logger import logger
from .middleware import apply_middleware

import mcp_server.tools  # noqa: F401 — registers all tool decorators

apply_middleware(mcp_app)


def main() -> None:
    logger.info("Starting MCP server (streamable-http) on %s:%s", MCP_HOST, MCP_PORT)
    starlette_app = mcp_app.streamable_http_app()
    uvicorn.run(starlette_app, host=MCP_HOST, port=MCP_PORT)


if __name__ == "__main__":
    main()
