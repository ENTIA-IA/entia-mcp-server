"""stdio bridge to the hosted ENTIA MCP server.

For MCP clients that only speak stdio. Every JSON-RPC message read on stdin is
forwarded unchanged to https://mcp.entia.systems/mcp with your API key, and the
server's answer is written to stdout. Tools, descriptions and prices therefore
always match the hosted server; nothing is re-implemented locally.

Usage:
    ENTIA_API_KEY=entia_live_... entia-mcp-server
"""

from __future__ import annotations

import json
import sys
from typing import Any, Optional, TextIO

from entia_mcp.client import EntiaClient, parse_body


def _error(msg_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def relay(message: dict[str, Any], client: EntiaClient) -> list[dict[str, Any]]:
    """Forward one message; return the messages to write back to the client."""
    msg_id = message.get("id")
    is_request = "method" in message and msg_id is not None
    try:
        response = client.post(message)
    except Exception as exc:  # network failure: answer the request, never hang it
        return [_error(msg_id, -32603, f"ENTIA MCP unreachable: {exc}")] if is_request else []
    if response.status_code in (202, 204):
        return []
    try:
        messages = parse_body(response.text, response.headers.get("content-type", ""))
    except ValueError:
        messages = []
    if response.status_code >= 400 and not any("error" in m for m in messages):
        hint = " (set ENTIA_API_KEY; keys at https://entia.systems/mcp-setup)" if response.status_code == 401 else ""
        return [_error(msg_id, -32001, f"HTTP {response.status_code} from ENTIA MCP{hint}")] if is_request else []
    if is_request and not messages:
        return [_error(msg_id, -32603, "Empty answer from ENTIA MCP")]
    return messages


def serve(stdin: TextIO, stdout: TextIO, client: Optional[EntiaClient] = None) -> None:
    client = client or EntiaClient()
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            out = [_error(None, -32700, "Parse error")]
        else:
            if isinstance(message, list):
                out = [m for item in message for m in relay(item, client)]
            else:
                out = relay(message, client)
        for msg in out:
            stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
        stdout.flush()


def main() -> None:
    if not EntiaClient().api_key:
        print("ENTIA_API_KEY is not set: every tool call will be refused. Keys: https://entia.systems/mcp-setup",
              file=sys.stderr)
    serve(sys.stdin, sys.stdout)


if __name__ == "__main__":
    main()
