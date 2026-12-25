"""Minimal client for the hosted ENTIA MCP server (https://mcp.entia.systems/mcp).

It speaks JSON-RPC 2.0 over Streamable HTTP and only knows how to call tools.
The tool catalogue is never hard-coded here: the hosted `tools/list` is the
source of truth.

Usage:
    client = EntiaClient(api_key="entia_live_...")
    client.call_tool("verify_company", {"country": "ES", "company_id": "A28015865"})
"""

from __future__ import annotations

import itertools
import json
import os
from typing import Any, Optional

import httpx

DEFAULT_MCP_URL = "https://mcp.entia.systems/mcp"
ACCEPT = "application/json, text/event-stream"


class EntiaAPIError(RuntimeError):
    """The hosted server answered with an HTTP or JSON-RPC error."""

    def __init__(self, message: str, status: Optional[int] = None, payload: Any = None) -> None:
        super().__init__(message)
        self.status = status
        self.payload = payload


def parse_body(text: str, content_type: str) -> list[dict[str, Any]]:
    """Return the JSON-RPC messages in a response body (plain JSON or SSE)."""
    if not text.strip():
        return []
    if "text/event-stream" in (content_type or ""):
        messages: list[dict[str, Any]] = []
        data_lines: list[str] = []
        for line in text.splitlines() + [""]:
            if line.startswith("data:"):
                data_lines.append(line[5:].lstrip())
            elif line == "" and data_lines:
                messages.append(json.loads("\n".join(data_lines)))
                data_lines = []
        return messages
    parsed = json.loads(text)
    return parsed if isinstance(parsed, list) else [parsed]


class EntiaClient:
    """Synchronous client. An API key is required, also for the first 50 free queries."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        url: Optional[str] = None,
        timeout: Optional[float] = None,
        transport: Optional[httpx.BaseTransport] = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("ENTIA_API_KEY", "")
        self.url = url or os.environ.get("ENTIA_MCP_URL", DEFAULT_MCP_URL)
        self.timeout = timeout or float(os.environ.get("ENTIA_TIMEOUT", "30"))
        self._http = httpx.Client(timeout=self.timeout, transport=transport)
        self._ids = itertools.count(1)
        self.session_id: Optional[str] = None

    def headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": ACCEPT}
        if self.api_key:
            headers["x-entia-key"] = self.api_key
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        return headers

    def post(self, message: dict[str, Any]) -> httpx.Response:
        """Send one JSON-RPC message and keep the session id the server assigns."""
        response = self._http.post(self.url, json=message, headers=self.headers())
        sid = response.headers.get("mcp-session-id")
        if sid:
            self.session_id = sid
        return response

    def request(self, method: str, params: Optional[dict[str, Any]] = None) -> Any:
        message = {"jsonrpc": "2.0", "id": next(self._ids), "method": method, "params": params or {}}
        response = self.post(message)
        if response.status_code >= 400:
            raise EntiaAPIError(
                f"HTTP {response.status_code} from {self.url}", response.status_code, response.text[:2000]
            )
        for msg in parse_body(response.text, response.headers.get("content-type", "")):
            if msg.get("id") == message["id"]:
                if "error" in msg:
                    raise EntiaAPIError(str(msg["error"].get("message")), response.status_code, msg["error"])
                return msg.get("result")
        raise EntiaAPIError("No JSON-RPC response for the request", response.status_code, response.text[:2000])

    def list_tools(self) -> list[dict[str, Any]]:
        return (self.request("tools/list") or {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return self.request("tools/call", {"name": name, "arguments": arguments})
