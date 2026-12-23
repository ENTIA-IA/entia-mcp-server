# curl

```bash
# Free, no key: countries, identifiers and price per level
curl -s https://mcp.entia.systems/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"coverage_and_prices","arguments":{"country":"ES"}}}'

# Paid (EUR 0.05 on Por uso, only when the company is found)
curl -s https://mcp.entia.systems/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -H "X-ENTIA-Key: $ENTIA_API_KEY" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"verify_company","arguments":{"country":"ES","company_id":"A28015865"}}}'

# Sanctions screening (EUR 0.25 when fully evaluated), Norway by organisation number
curl -s https://mcp.entia.systems/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -H "X-ENTIA-Key: $ENTIA_API_KEY" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"screen_sanctions","arguments":{"country":"NO","company_id":"923609016"}}}'
```

The answer is in `result.structuredContent` as `{"data": ..., "recibo": ...}`. Without a key, a paid tool
answers HTTP 401 and nothing is charged. Prices exclude taxes.
