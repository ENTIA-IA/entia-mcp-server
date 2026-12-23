# ENTIA in ChatGPT

ChatGPT connects to remote MCP servers with OAuth. ENTIA supports OAuth 2.1 with dynamic client registration,
so no key is pasted into ChatGPT.

1. In ChatGPT, open Settings, *Apps & Connectors*, *Advanced settings*, and turn on *Developer mode*
   (available on the plans OpenAI lists for it).
2. *Create* a connector: name `ENTIA`, MCP server URL `https://mcp.entia.systems/mcp`, authentication *OAuth*.
3. Sign in to ENTIA when ChatGPT asks. If you have no plan yet, activate one at https://entia.systems/mcp-setup.
4. In a chat, enable the ENTIA connector and ask: *"Use ENTIA to verify the Spanish company with NIF A28015865
   and screen it for sanctions. Give me the receipt ids."*

`coverage_and_prices` is free. The other tools are charged per query with data on your ENTIA plan (EUR 0.05 to 9.90,
excluding taxes). OpenAI's own steps and plan availability may change: https://help.openai.com
