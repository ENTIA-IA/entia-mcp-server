# AGENTS.md

This repository publishes the public catalogue metadata for the ENTIA MCP server and a thin client.

- **Hosted endpoint (production):** `https://mcp.entia.systems/mcp` (Streamable HTTP, API key or OAuth 2.1).
- **Source of truth:** the live `tools/list` of the hosted endpoint and `https://entia.systems/.well-known/mcp.json` / `ai-pricing.json`. `README.md`, `server.json` and `glama.json` must mirror them exactly: 9 tools (coverage_and_prices free, the other 8 paid), first 50 queries with data free per customer (never call it a free plan), no inflated figures.
- `entia_mcp/server.py` is a transparent stdio bridge: it must never re-implement or hard-code tools.
- Do not describe how ENTIA obtains or combines company identifiers; link https://entia.systems/mcp-sources instead.
- Registry identity: `io.github.entia-systems-core/entity-verification` (publish a new version, never a new name).
