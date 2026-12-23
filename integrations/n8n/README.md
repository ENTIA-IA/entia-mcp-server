# ENTIA workflows for n8n

Three workflows ready to import (*Workflows, Import from file*). Tested on n8n 2.50.

| Workflow | What it does | ENTIA cost per run (Por uso) |
|---|---|---|
| [`entia-verify-supplier.json`](entia-verify-supplier.json) | Webhook or manual run: verifies a company in its official register (`verify_company`) and screens it against EU, UN, OFAC and UK sanctions (`screen_sanctions`). Answers `OK`, `REVIEW`, `BLOCK` or `ERROR` with the signed receipt ids. | up to EUR 0.30 |
| [`entia-sanctions-before-payment.json`](entia-sanctions-before-payment.json) | Webhook for a payment request: confirms the payee is exactly one company in its official register, screens it, and only releases the payment on a clean, complete screening. Anything else is held for a human. | up to EUR 0.30 |
| [`entia-counterparty-agent.json`](entia-counterparty-agent.json) | Chat agent with the ENTIA MCP server as a tool (MCP Client Tool, HTTP Streamable). Ask in plain language: *"Can we sign with A28015865? Check identity, sanctions and public contracts."* | depends on the questions |

Prices exclude taxes. ENTIA charges only answers with data; failed calls (401, 429, invalid input) are never
charged, and the same query repeated on the same UTC day is charged once. `coverage_and_prices` is free.

## Setup (2 minutes)

1. Get a key at https://entia.systems/mcp-setup.
2. In n8n, create a credential of type **Header Auth** named `ENTIA API key`: *Name* `X-ENTIA-Key`, *Value* your key.
3. Import a workflow and select that credential in the ENTIA nodes (the import leaves a placeholder).
   Protect the Webhook with a second *Header Auth* credential (for example `X-Webhook-Secret`) so nobody else
   can spend your ENTIA quota or trigger a payment release. Without the header, n8n answers 403 and ENTIA is not called.
4. Press *Run with example* (Telefónica, NIF A28015865), or activate the workflow and POST to its webhook:

```bash
curl -X POST https://YOUR-N8N/webhook/entia-verify-supplier \
  -H "X-Webhook-Secret: $WEBHOOK_SECRET" -H "Content-Type: application/json" -d '{"nif":"A28015865","ref":"supplier-0001"}'

curl -X POST https://YOUR-N8N/webhook/entia-screen-before-paying \
  -H "X-Webhook-Secret: $WEBHOOK_SECRET" -H "Content-Type: application/json" \
  -d '{"pago_id":"INV-2026-0042","importe":1250,"moneda":"EUR","beneficiario":{"nif":"A28015865"}}'
```

Input: `nif` (Spain), or `pais` + `id` (FR SIREN/SIRET, GB company number, NO orgnr, FI Y-tunnus, EE registrikood, IE CRO, or
`pais: "LEI"` with the LEI), or `nombre`. An empty or invalid input answers HTTP 400 without calling ENTIA.

## How decisions are made (fail-closed)

| ENTIA answer | Verify supplier | Before payment |
|---|---|---|
| Found, `SIN_COINCIDENCIAS`, full coverage | `OK` | `RELEASE` |
| Not found, or more than one company matches | `REVIEW` | `HOLD` |
| Answer without a signed receipt | `ERROR` | `HOLD` |
| `REVISAR` (possible match), `NO_EVALUADO` or `cobertura_parcial` | `REVIEW` | `HOLD` |
| `COINCIDENCIA` (exact match) | `BLOCK` | `BLOCK` |
| 401, 429 or any error | `ERROR` (HTTP 502) | `HOLD` |

A sanctions match always requires human review, and no match does not replace due diligence. ENTIA never
returns natural persons.

The two deterministic workflows use the plain *HTTP Request* node (JSON-RPC `tools/call` to
`https://mcp.entia.systems/mcp`), so they run on any recent n8n. The answer is read from
`result.structuredContent` (`{data, recibo}`); each receipt can be verified offline with ENTIA's public key
(see [`examples/python/verify_receipt.py`](../../examples/python/verify_receipt.py)).

Connect the *Release payment* and *Hold for review* placeholders to your bank, ERP, Slack or ticketing nodes.
The webhook answers with the decision before those branches run, so a failure in your release step is not
reported to the caller: log it there. Deduplicate repeated payment requests in your own system (`pago_id`).
