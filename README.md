# ENTIA MCP Server — counterparty verification for AI agents

Before your agent contracts, pays or recommends a company, ENTIA checks it against **official registers only** and returns
the proof. Remote MCP server: `https://mcp.entia.systems/mcp` (Streamable HTTP).

**15,873,540 companies** can be checked in 5 national registers, plus 494,338 Spanish companies and 3,134,710 active LEI
entities worldwide:

| Register | Identifier (`country` + `company_id`) | Companies |
|---|---|---|
| France | SIREN / SIRET | 9,014,434 |
| United Kingdom | Company number | 5,492,721 |
| Norway | Organisation number | 696,274 |
| Spain | NIF / CIF | 494,338 |
| Estonia | Registrikood | 348,979 |
| Ireland | CRO number | 321,132 |

Finland (Y-tunnus) is also covered; its register is not included in the total. Counted on 2026-12-24. `coverage_and_prices` returns the current figure and its definition per country.

## 9 MCP tools

Same price in every country. Prices exclude taxes. Tools named `spain_*` cover Spain only.

| Tool | What it answers | Price (Por uso) | BUILD / INTEGRATE units |
|---|---|---|---|
| `coverage_and_prices` | Which countries ENTIA covers, what each tool returns in each country, the identifier it needs and the price per level. Call it first. | Free, no key needed | 0 |
| `verify_company` | Is the company registered and what is its legal identity? Spain by NIF/CIF or exact legal name: legal name with the NIF attributed by ENTIA Identity Graph, and whether the registry level has the Commercial Registry sheet for it. FR, GB, NO, FI, EE, IE by `country` + `company_id`; any company by LEI. | EUR 0.05 per query when the company is found | 1 |
| `spain_commercial_registry` | Spain, registry level: the Commercial Registry sheet (Hoja) and BORME acts of a company by NIF/CIF or exact legal name. If no sheet is linked, nothing is returned and nothing is charged. | EUR 0.50 per query with the sheet | 10 |
| `screen_sanctions` | Is it on the EU, UN or UK consolidated sanctions lists, or the US OFAC SDN list? (entities only; a match requires human review) | EUR 0.25 per evaluated screening (match, review or no match) | 5 |
| `public_contracts_and_grants` | Which public contracts and grants has it received? (PLACSP, BDNS, TED, CORDIS) | EUR 0.10 per query with data | 2 |
| `spain_regional_registers` | Is it in one of five Spanish regional registers? Cooperatives of Andalusia and Galicia, industrial safety agents of Catalonia, installation companies of Aragon, social care centre owners of Madrid | EUR 0.05 per query with data | 1 |
| `counterparty_due_diligence_report` | The full counterparty file in one call and one receipt: identity in the official register, sanctions screening, public contracts and grants; in Spain also the registry sheet, BORME acts and five regional registers. Each section says what was not available. | EUR 1.50 per file, only when the company is found and the sanctions screening is complete | 30 |
| `monitor_company` | Watch a company and get daily alerts on changes in its official register, sanctions lists and public contracts and grants (`action` = start, list, alerts, stop; optional signed webhook). | EUR 0.20 per company per month, charged at start only when the company is found, then every 30 days while active; list, alerts and stop are free | 4 per company per month |
| `spain_market_report` | ENTIA Market Intelligence, Spain only: market report of a company's business group from the official open data of the CNMC. Telecoms (mobile, FTTH, broadband, number portability, revenue) and electricity (supply points), with shares, 12-month changes and the market leader. By `company_id` or `company_name`, optional `sector`. Each figure names its CNMC dataset and period; the block derived from CNMC data is delivered under CC BY-SA 4.0 with attribution. | EUR 9.90 per report, only when the business group has official CNMC figures in the sector | 198 |

Every answer attributes each source and carries a provenance receipt signed by ENTIA (Ed25519; not a qualified eIDAS
signature). Natural persons (sole traders, directors) are never returned. Failed calls are never charged, and the same
query repeated on the same UTC day is charged once.

Tool names and arguments are in English since 2026-12-23. The earlier Spanish names keep working, so existing integrations
do not need to change: `verificar_empresa`, `verificar_empresa_registro`, `riesgo_sanciones`, `contratos_y_ayudas`,
`habilitaciones`, `expediente_contraparte`, `vigilar_contraparte`, `informe_mercado` and `cobertura`. Signed answers and
receipts keep their original field names and tool names.

## Plans

| Plan | Price | Includes |
|---|---|---|
| Por uso | No monthly fee | Prepaid balance of EUR 5, 20 or 50. Each query with data deducts its price (prices above); you never spend more than the balance. |
| BUILD | EUR 99 / month | 2,300 weighted units / month (1 unit = EUR 0.05 of the Por uso price) |
| INTEGRATE | EUR 399 / month | 10,000 weighted units / month |
| Empresa | On request | Volume and contract terms: https://entia.systems/mcp-setup#enterprise |

**First 50 queries free.** Each customer gets 50 queries with data at no cost, once, on Por uso, BUILD and INTEGRATE,
without a card and with a verified email: https://entia.systems/mcp-setup#free. `counterparty_due_diligence_report`,
`monitor_company` and `spain_market_report` are always paid. Nothing is charged automatically when the 50 run out.

The 8 paid tools require a key, also during the 50 free queries. `coverage_and_prices` and `tools/list` are public. Canonical prices:
[ai-pricing.json](https://entia.systems/.well-known/ai-pricing.json).

## Connect (< 2 minutes)

1. Get a key at **https://entia.systems/mcp-setup** (50 free queries with a verified email, or Stripe checkout; accept the
   conditions).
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

`Authorization: Bearer <key>` is also accepted. Without a key, a call to a paid tool returns HTTP 401.

**opencode, Cline, GitHub Copilot CLI, Gemini CLI and Qwen Code** — these clients offer to sign in only while connecting.
Use `https://mcp.entia.systems/mcp/connect`: same server and tools, but it asks for access on the first request.
Setup for each one: [`integrations/sign-in-on-connect/`](integrations/sign-in-on-connect/).

**Quick test** (lists the tools, no key needed):

```bash
curl -s -X POST https://mcp.entia.systems/mcp \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

## Ready-made integrations and examples

- **Clients:** one-file configs for Claude Code, ChatGPT, Cursor, Windsurf, VS Code and Codex in [`integrations/`](integrations/).
- **n8n:** import-ready workflows to verify a supplier and to screen a payee before paying, plus a chat agent, in [`integrations/n8n/`](integrations/n8n/).
- **Code:** [Python](examples/python/supplier_check.py), [Node.js](examples/node/supplier_check.mjs) and [curl](examples/curl/README.md) supplier checks with a fail-closed decision.
- **Receipts:** verify any ENTIA answer offline (data hash + Ed25519 signature) with `entia_mcp.verify_receipt` or [`examples/python/verify_receipt.py`](examples/python/verify_receipt.py).

## Links

- Product page: https://entia.systems/mcp-counterparty-verification
- Market report: https://entia.systems/mcp-market-report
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
from entia_mcp import EntiaClient, tool_payload, verify_receipt

answer = tool_payload(EntiaClient().call_tool("verify_company", {"country": "ES", "company_id": "A28015865"}))
verify_receipt(answer)   # needs: pip install "entia-mcp[verify] @ git+https://github.com/ENTIA-IA/entia-mcp-server"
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

<!-- last-synced: 2026-12-25 — English tool names (9 tools), volume counted 2026-12-24; mirrors the live tools/list. -->
