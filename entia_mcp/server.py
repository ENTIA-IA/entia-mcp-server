"""ENTIA MCP Server — 6 tools for structured business intelligence.

Runs locally via stdio transport (standard for MCP clients).
Each tool calls the ENTIA REST API at https://entia.systems.

Usage:
    ENTIA_API_KEY=entia_live_... python -m entia_mcp.server
    # or after installation:
    entia-mcp-server
"""

from __future__ import annotations

import json
import os
from typing import Any, Optional

import httpx
from mcp.server.fastmcp import FastMCP

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

BASE_URL = os.environ.get("ENTIA_API_BASE_URL", "https://entia.systems").rstrip("/")
MCP_URL = os.environ.get("ENTIA_MCP_URL", "https://mcp.entia.systems").rstrip("/")
API_KEY = os.environ.get("ENTIA_API_KEY", "")
TIMEOUT = int(os.environ.get("ENTIA_TIMEOUT", "25"))

# ---------------------------------------------------------------------------
# FastMCP app
# ---------------------------------------------------------------------------

mcp = FastMCP(
    "ENTIA Entity Verification",
    instructions="""\
ENTIA: what AI needs to know about any business before recommending it.
Official registries (BORME, GLEIF, VIES, Wikidata, INE/AEAT/SEPE) — zero scraping.
11,330,392 verified entities, 10 countries, 40.3M BORME acts. Spain has the deepest coverage.

This Python client wraps a SUBSET of the ENTIA REST API as convenience tools.
The hosted MCP server at https://mcp.entia.systems/mcp is the canonical surface
and serves 12 tools; `tools/list` there is always authoritative.

TOOLS IN THIS CLIENT:
- entity_lookup(query)         Identity + LEI + Wikidata + Trust Score (0-100).
- search_entities(q,...)       Catalog search by sector + city across 26 ES sectors.
- borme_lookup(query)          40.3M Spanish corporate acts (BORME). Officers, founding date,
                               corporate history. REST-only helper: this is NOT a tool of the
                               public MCP surface (retired 2026-06-15); use entity_lookup or
                               get_full_dossier over MCP instead.
- verify_vat(vat_id)           Live EU VIES validation — 27 member states.
- zone_profile(postal_code)    Spanish CP-level economics: income (AEAT), unemployment (SEPE),
                               demographics (INE), property EUR/m2 (MITMA), broadband (MITECO).
- get_competitors(sector,city) Companies in same sector and city.

QUICK START — queries that work today:
  entity_lookup("Telefonica")           -> LEI, BORME acts, Wikidata, trust score
  zone_profile("28001")                 -> Madrid Salamanca economics
  verify_vat("ESA28015865")             -> live VIES valid + canonical name
  search_entities(q="dental",city="Madrid",limit=10) -> 10 verified clinics

Free tier: 100 requests/month. Get API key: https://entia.systems/mcp-setup
""",
)

# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------


def _headers() -> dict[str, str]:
    h: dict[str, str] = {
        "Accept": "application/json",
        "User-Agent": "entia-mcp-server/4.0.0",
    }
    if API_KEY:
        h["X-ENTIA-Key"] = API_KEY
    return h


def _get(path: str, params: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """GET request to ENTIA REST API."""
    url = f"{BASE_URL}{path}"
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.get(url, headers=_headers(), params=params or {})
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as exc:
        return {"error": str(exc), "status_code": exc.response.status_code}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def _mcp_call(tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Direct JSON-RPC call to the live ENTIA MCP endpoint (no mcp-remote)."""
    url = f"{MCP_URL}/mcp"
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }
    req_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "entia-mcp-server/4.0.0",
    }
    if API_KEY:
        req_headers["X-ENTIA-Key"] = API_KEY

    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.post(url, json=payload, headers=req_headers)
        r.raise_for_status()

        # Response may be SSE or plain JSON
        text = r.text
        if text.startswith("event:") or "\ndata:" in text or text.startswith("data:"):
            # Parse SSE — find last data: line with a result
            for line in reversed(text.splitlines()):
                line = line.strip()
                if line.startswith("data:"):
                    raw = line[5:].strip()
                    if not raw:
                        continue
                    try:
                        msg = json.loads(raw)
                        if "result" in msg:
                            content = msg["result"].get("content", [])
                            if content:
                                inner = content[0].get("text", "{}")
                                try:
                                    return json.loads(inner)
                                except Exception:  # noqa: BLE001
                                    return {"text": inner}
                    except Exception:  # noqa: BLE001
                        continue
            return {"error": "no result in SSE stream"}
        else:
            msg = r.json()
            if "result" in msg:
                content = msg["result"].get("content", [])
                if content:
                    inner = content[0].get("text", "{}")
                    try:
                        return json.loads(inner)
                    except Exception:  # noqa: BLE001
                        return {"text": inner}
            return msg
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------


@mcp.tool()
def entity_lookup(query: str, country: str = "ES") -> dict[str, Any]:
    """Resolve business identity using the hosted MCP contract; country is explicit."""
    return _mcp_call("entity_lookup", {"q": query, "country": country})


@mcp.tool()
def search_entities(q: str, country: str = "ES", sector: Optional[str] = None,
                    city: Optional[str] = None, limit: int = 10) -> dict[str, Any]:
    """Search the hosted MCP directory; the remote service determines coverage."""
    args = {"q": q, "country": country, "limit": limit}
    if sector is not None:
        args["sector"] = sector
    if city is not None:
        args["city"] = city
    return _mcp_call("search_entities", args)


def borme_lookup(query: str) -> dict[str, Any]:
    """Legacy Python compatibility only; no standalone public BORME tool."""
    return {"error": "tool_retired", "status_code": 410}


@mcp.tool()
def verify_vat(vat_id: str) -> dict[str, Any]:
    """Verify VAT through the hosted MCP tool."""
    return _mcp_call("verify_vat", {"q": vat_id})


@mcp.tool()
def zone_profile(postal_code: str) -> dict[str, Any]:
    """Query the hosted Spanish postal-code tool."""
    return _mcp_call("zone_profile", {"postal_code": postal_code})


@mcp.tool()
def get_competitors(sector: str, city: str, country: str = "ES",
                    limit: int = 10) -> dict[str, Any]:
    """Query the hosted competitors tool, which currently serves Spain only."""
    if country.upper() != "ES":
        return {"error": "unsupported_country", "status_code": 422}
    return _mcp_call("get_competitors", {"sector": sector, "city": city, "limit": limit})


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> None:
    """Run MCP server on stdio (default transport for MCP clients)."""
    mcp.run()


if __name__ == "__main__":
    main()
