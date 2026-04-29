# Spink AI MCP Server

A lightweight [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that gives AI assistants (Claude, Cursor, etc.) access to the Spink podcast knowledge base.

The MCP server itself contains **no data or AI logic** — it is a thin HTTP proxy. All search, retrieval, and ranking happen inside the Spink REST API; this server translates MCP tool calls into API requests and streams the results back.

---

## How it works

```
AI assistant (Claude / Cursor / ...)
        │  MCP (streamable-http)
        ▼
  spinkai_mcp   ──── HTTP ────▶   Spink REST API
  (this repo)                      (API_BASE_URL)
```

Three tools are exposed over MCP:

| Tool | What it does |
|------|-------------|
| `search` | Semantic search over podcast knowledge units |
| `get` | Fetch a unit, episode, or transcript by ID |
| `discover` | List available episodes or speakers |

---

## Requirements

- Python 3.11+
- Access to a running Spink REST API (set `API_BASE_URL`)

---

## Local setup

### 1. Clone the repo

```bash
git clone https://github.com/Nexlin-AI/spinkai_mcp.git
cd spinkai_mcp
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Copy the example env file and fill in your values:

```bash
cp .env.example .env
```

Open `.env` and set `API_BASE_URL` to point at the Spink REST API:

```dotenv
API_BASE_URL=https://dev-mcpapi.spink.ai
```

> **Tip:** You can also override the listen host/port with `MCP_HOST` and `MCP_PORT` if needed.

### 5. (Optional) Edit `config.yml`

`config.yml` holds default values that `.env` overrides. You can change the MCP server name, port, or default API URL here without needing an `.env` file.

---

## Running the server

```bash
python -m mcp_server
```

You should see:

```
INFO     | MCP app 'spink' configured on 0.0.0.0:8000
INFO     | Starting MCP server (streamable-http) on 0.0.0.0:8000
```

The server listens on `http://0.0.0.0:8000/mcp` by default.

---

## Connecting an AI assistant

### Cursor

Add the following to your Cursor MCP config (`~/.cursor/mcp.json` or the project-level `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "spink": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

Restart Cursor. The `search`, `get`, and `discover` tools will appear in the MCP tools panel.

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "spink": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/spinkai_mcp",
      "env": {
        "API_BASE_URL": "https://dev-mcpapi.spink.ai"
      }
    }
  }
}
```

### MCP Inspector (browser-based testing)

```bash
npx @modelcontextprotocol/inspector http://localhost:8000/mcp
```

This opens a UI where you can invoke tools manually and inspect responses.

---

## Available tools

### `search`

Semantic search over podcast knowledge units.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | string | **required** | Natural language search query |
| `speaker` | string | — | Filter by speaker name |
| `episode_id` | string | — | Filter by episode ID (e.g. `ep054`) |
| `platform` | string | — | Filter by platform (e.g. `lenny_podcast`) |
| `type` | string | — | Unit type: `argument`, `support-evidence`, `support-example`, `support-anecdote`, `support-quote`, `background`, `question` |
| `tag` | string | — | Tag prefix filter (e.g. `growth/`) |
| `published_after` | string | — | ISO date — only episodes on/after this date |
| `published_before` | string | — | ISO date — only episodes on/before this date |
| `limit` | int | `5` | Max results |
| `compact` | bool | `false` | Return slim previews instead of full content |
| `offset` | int | `0` | Pagination offset |

**Example:**
```
search(query="product-led growth strategies", limit=3)
```

---

### `get`

Retrieve a unit, transcript, or episode by ID.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `id` | string | **required** | Record ID (see prefixes below) |
| `include_children` | bool | `false` | Return direct children / episode outline |
| `include_transcript` | bool | `false` | Include full raw transcript text (expensive — only use when explicitly needed) |
| `depth` | int | `1` | Levels of children to traverse |

**ID prefixes:**

| Prefix | Returns |
|--------|---------|
| `unit_*` | Full knowledge unit |
| `tx_*` | Episode metadata (transcripts collection) |
| `ep*` | Episode metadata + topic outline |
| `claim_*` or other | Unit lookup by payload `id` field |

**Example:**
```
get(id="ep054", include_children=true)
get(id="unit_ep054_1-3-2")
```

---

### `discover`

List available episodes or speakers.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `list` | string | **required** | `"episodes"` or `"speakers"` |
| `platform` | string | — | Filter by platform |
| `speaker` | string | — | Filter by speaker name |
| `tag` | string | — | Tag substring filter |
| `published_after` | string | — | ISO date lower bound |
| `published_before` | string | — | ISO date upper bound |
| `limit` | int | `20` | Max items |
| `offset` | int | `0` | Pagination offset |

**Example:**
```
discover(list="episodes", platform="lenny_podcast", limit=10)
discover(list="speakers")
```

---

## Configuration reference

All values can be overridden by environment variables.

| `config.yml` key | Env var | Default | Description |
|------------------|---------|---------|-------------|
| `mcp.api_base_url` | `API_BASE_URL` | `https://dev-mcpapi.spink.ai` | Spink REST API base URL |
| `mcp.host` | `MCP_HOST` | `0.0.0.0` | MCP server bind host |
| `mcp.port` | `MCP_PORT` | `8000` | MCP server port |
| — | `LOG_DIR` | `./logs` | Directory for rotating log files |

---

## Project structure

```
spinkai_mcp/
├── mcp_server/
│   ├── server.py        # Entry point — starts uvicorn
│   ├── app.py           # FastMCP app instance
│   ├── config.py        # Config loading (env + config.yml)
│   ├── api_client.py    # Shared httpx client for the REST API
│   ├── middleware.py    # Request logging (+ auth/rate-limit placeholders)
│   ├── logger.py        # Rotating file + console logger
│   ├── helpers.py       # JSON serialization utilities
│   └── tools/
│       ├── search.py    # search tool
│       ├── get.py       # get tool
│       └── discover.py  # discover tool
├── config.yml           # Default configuration
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template
└── README.md
```

---

## Logs

Rotating log files are written to `./logs/` (or `LOG_DIR`) with the naming pattern:

```
spinkai_mcp_<version>_<timestamp>.log
```

Console output shows `INFO` level and above; log files capture `DEBUG` and above.

---

## License

See [LICENSE](LICENSE) if present, or contact Nexlin AI.
