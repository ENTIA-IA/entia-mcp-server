# ENTIA in Cursor

Two ways to connect. Both give your agent the 9 ENTIA tools; `coverage_and_prices` is free.

## A. API key (recommended for teams and CI)

1. Get a key at https://entia.systems/mcp-setup and export it: `export ENTIA_API_KEY=entia_live_...`
2. Copy [`mcp.json`](mcp.json) to `.cursor/mcp.json` in your project (or `~/.cursor/mcp.json` for every project).
3. Start Cursor from that shell so it sees the variable. On Linux, a Cursor launched from the desktop does not
   read `.bashrc`/`.zshrc`; set the variable system-wide or start Cursor from a terminal.

## B. One-click install with OAuth

Paste this link in your browser; Cursor opens and asks you to sign in to ENTIA (OAuth 2.1):

```
cursor://anysphere.cursor-deeplink/mcp/install?name=entia&config=eyJ1cmwiOiJodHRwczovL21jcC5lbnRpYS5zeXN0ZW1zL21jcCJ9
```

The `config` parameter is base64 of `{"url":"https://mcp.entia.systems/mcp"}`; no key is embedded.

**Cursor CLI:** it signs in only while connecting, so use `https://mcp.entia.systems/mcp/connect` as the `url`, without
the `headers` block.

## Try it

Ask the agent, for example:

- *"Use ENTIA coverage_and_prices to show which countries and identifiers you can check, and the price of each tool."* (free)
- *"Before we add this supplier to `vendors.yaml`, verify NIF A28015865 with ENTIA and screen it for sanctions. Show the receipt ids."* (EUR 0.05 + 0.25)
- *"Write a pre-commit check that calls ENTIA screen_sanctions for every new counterparty in `suppliers.csv` and fails unless the result is SIN_COINCIDENCIAS with full coverage."*

[`.cursor/rules/entia.mdc`](rules/entia.mdc) tells the agent how to read ENTIA answers (missing fields are
missing, a match needs human review, cite the receipt). Copy it to `.cursor/rules/` in your project.

Prices (Por uso, exclude taxes): verify_company and spain_regional_registers EUR 0.05, public_contracts_and_grants EUR 0.10,
spain_commercial_registry EUR 0.50 and counterparty_due_diligence_report EUR 1.50, only when the answer has data;
screen_sanctions EUR 0.25 for every completed screening, with or without a match; monitor_company EUR 0.20 per
company and month; spain_market_report EUR 9.90 per report with data. Plans: https://entia.systems/mcp-setup
