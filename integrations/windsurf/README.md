# ENTIA in Windsurf (Cascade)

1. Get a key at https://entia.systems/mcp-setup and export it: `export ENTIA_API_KEY=entia_live_...`
2. In Cascade, open the MCP panel and choose *View raw config* (`~/.codeium/windsurf/mcp_config.json`).
3. Merge [`mcp_config.json`](mcp_config.json) into it and refresh the MCP servers.

Try: *"Use ENTIA to verify NIF A28015865 and screen it for sanctions; show the receipt ids."*
The usage notes for agents are in [`../cursor/rules/entia.mdc`](../cursor/rules/entia.mdc) and work as a Windsurf rule too.
