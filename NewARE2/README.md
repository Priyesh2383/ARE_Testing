# AI-powered ITSM Incident Management

Run instructions:

1. Start Ollama server (required for LLM):

```bash
ollama serve
```

2. (Option A) Start MCP server separately:

```bash
python -m mcp_server
```

3. Start FastAPI app (it will spawn the MCP server if not already running):

```bash
uvicorn app.main:app --reload
```

API endpoints:
- `POST /incident` {"text": "..."}
- `GET /incidents?status=}"
- `POST /command` {"command": "...", "params": {...}}

Notes:
- MCP server exposes tools over a simple newline-delimited JSON stdio protocol.
- Ollama SDK is used when available, otherwise the `ollama` CLI is used as a fallback.
