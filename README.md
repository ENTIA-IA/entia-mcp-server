# ENTIA MCP Server — counterparty verification for AI agents

Before your agent contracts, pays or recommends a company, ENTIA checks it against **official registers only** and returns
the proof. Remote MCP server: `https://mcp.entia.systems/mcp` (Streamable HTTP).

## 4 MCP tools

| Tool | What it answers | Price (Por uso) |
|---|---|---|
| `verificar_empresa` | Is the company registered and what is its legal identity? Spain by NIF/CIF or exact legal name: legal name and, where ENTIA holds a verified NIF-to-sheet link, the Commercial Registry sheet (Hoja) and BORME acts; otherwise the identity from the ENTIA Identity Graph, labelled as such. FR, GB, NO, FI, IE by `pais` + official id; any company by LEI. | EUR 0.05 per query with data |
| `riesgo_sanciones` | Is it on the EU, UN, OFAC or UK consolidated sanctions lists? (entities only; a match requires human review) | EUR 0.10 per query |
| `contratos_y_ayudas` | Which public contracts and grants has it received? (PLACSP, BDNS, TED, CORDIS) | EUR 0.10 per query with data |
| `habilitaciones` | In which official Spanish sector and regional registers is it listed? (Spain only) | EUR 0.05 per query with data |

Every answer attributes each source and carries a provenance receipt signed by ENTIA (Ed25519; not a qualified eIDAS
signature). Natural persons (sole traders, directors) are never returned. Failed calls are never charged.

## Plans

| Plan | Price | Includes |
|---|---|---|
| Por uso | No monthly fee | Pay per query with data (prices above), billed monthly. Monthly spending cap EUR 50, raised on request. |
| BUILD | EUR 99 / month | 2,300 weighted units / month |
| INTEGRATE | EUR 399 / month | 10,000 weighted units / month |

There is no free plan: the 4 tools require a key. `tools/list` is public. Canonical prices:
[ai-pricing.json](https://entia.systems/.well-known/ai-pricing.json).

## Connect (< 2 minutes)

1. Get a key at **https://entia.systems/mcp-setup** (Stripe checkout; accept the conditions).
2. Add the server to your client.

**Claude** (claude.ai or Claude Desktop): Settings → Connectors → Add custom connector →
`https://mcp.entia.systems/mcp`. Claude signs in with OAuth 2.1.

**Cursor, Codex and other clients** — send the key in the `X-ENTIA-Key` header:

```json
{
  "mcpServers": {
    "entia": {
      "url": "https://mcp.entia.systems/mcp",
      "headers": { "X-ENTIA-Key": "YOUR_KEY" }
    }
  }
}
```

`Authorization: Bearer <key>` is also accepted. Without a key, a tool call returns HTTP 401.

**Quick test** (lists the tools, no key needed):

```bash
curl -s -X POST https://mcp.entia.systems/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Links

- Product page: https://entia.systems/mcp-counterparty-verification
- Setup and keys: https://entia.systems/mcp-setup
- Documentation: https://entia.systems/mcp-docs
- Sources and licences: https://entia.systems/mcp-sources
- Server manifest: https://entia.systems/.well-known/mcp.json

## About

Built by [PrecisionAI Marketing OÜ](https://entia.systems) (Tallinn, Estonia, EU).

## Python client and stdio bridge

`entia_mcp/` is a thin client for the hosted server. It never re-implements tools: the hosted `tools/list` is the
source of truth.

```bash
pip install git+https://github.com/ENTIA-IA/entia-mcp-server
ENTIA_API_KEY=entia_live_... entia-mcp-server   # stdio bridge for clients that only speak stdio
```

```python
from entia_mcp import EntiaClient
EntiaClient().call_tool("verificar_empresa", {"pais": "GB", "id": "00102498"})
```

## License

**Code: MIT** (see [`LICENSE`](LICENSE)). This server is a thin MCP wrapper: it
speaks JSON-RPC and forwards every message to the hosted ENTIA MCP server. Keeping the wrapper open is
deliberate — it lets any client audit exactly what is sent and returned.

**Data: proprietary — MIT does not apply to it.** The verified-entity corpus
reached through this server is licensed separately and access is controlled by
API key. Use of the data is governed by the
[Data Licensing Framework](https://entia.systems/legal/en/data-licensing),
the [MCP Terms](https://entia.systems/legal/en/mcp-terms) and the
[Terms of Service](https://entia.systems/terms), and is protected by the
sui generis database right (Directive 96/9/EC). Cloning this repository grants
no right whatsoever over the corpus.

<!-- last-synced: 2026-12-16 — Product 1 launch: tools/list (4 tools), ai-pricing.json v2.0.0. -->
