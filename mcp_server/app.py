"""Shared FastMCP app instance.

MCP tools proxy all requests to the Spink REST API via HTTP.
"""

from mcp.server.fastmcp import FastMCP

from .config import MCP_SERVER_NAME, MCP_HOST, MCP_PORT
from .logger import logger

mcp_app = FastMCP(MCP_SERVER_NAME, host=MCP_HOST, port=MCP_PORT)
logger.info("MCP app '%s' configured on %s:%s", MCP_SERVER_NAME, MCP_HOST, MCP_PORT)
