"""ENTIA Counterparty Verification: thin client and stdio bridge for the hosted MCP server."""

from entia_mcp.client import EntiaClient, EntiaAPIError
from entia_mcp.receipt import EntiaToolError, ReceiptError, tool_payload, verify_receipt

__all__ = ["EntiaClient", "EntiaAPIError", "EntiaToolError", "ReceiptError", "tool_payload", "verify_receipt"]
__version__ = "5.2.1"
