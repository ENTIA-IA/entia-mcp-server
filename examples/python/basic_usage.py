"""Call the hosted ENTIA MCP server from Python.

    ENTIA_API_KEY=entia_live_... python examples/python/basic_usage.py

Charged on the Por uso plan only when the answer returns data
(verify_company EUR 0.05). Prices exclude taxes.
"""

import json

from entia_mcp import EntiaClient

client = EntiaClient()
print([tool["name"] for tool in client.list_tools()])
result = client.call_tool("verify_company", {"country": "GB", "company_id": "00102498"})
print(json.dumps(result, indent=2, ensure_ascii=False)[:2000])
