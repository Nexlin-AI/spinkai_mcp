"""MCP server configuration — env vars override config.yml defaults."""

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# ── config.yml ───────────────────────────────────────────────────────────

_config_path = PROJECT_ROOT / "config.yml"
if _config_path.exists():
    with open(_config_path) as _f:
        _config = yaml.safe_load(_f) or {}
else:
    _config = {}

_project = _config.get("project", {})
_mcp = _config.get("mcp", {})

# ── Project ──────────────────────────────────────────────────────────────

PROJECT_NAME = _project.get("name", "spinkai_mcp")
PROJECT_VERSION = _project.get("version", "0.0.0")

# ── MCP server ───────────────────────────────────────────────────────────

MCP_SERVER_NAME = _mcp.get("server_name", "spink")
MCP_HOST = os.getenv("MCP_HOST", _mcp.get("host", "0.0.0.0"))
MCP_PORT = int(os.getenv("MCP_PORT", _mcp.get("port", 8000)))

API_BASE_URL = os.getenv("API_BASE_URL", _mcp.get("api_base_url", "https://dev-mcpapi.spink.ai"))

# ── Logging ──────────────────────────────────────────────────────────────

LOG_DIR = Path(os.getenv("LOG_DIR", str(PROJECT_ROOT / "logs")))
