"""ENTIA Counterparty Verification: thin client and stdio bridge for the hosted MCP server."""

from entia_mcp.client import EntiaClient, EntiaAPIError

__all__ = ["EntiaClient", "EntiaAPIError"]
__version__ = "5.0.0"
