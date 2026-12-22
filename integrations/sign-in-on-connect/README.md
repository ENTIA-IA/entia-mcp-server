# opencode, Cline, GitHub Copilot CLI, Gemini CLI and Qwen Code

These clients offer to sign in only when the server asks for it while connecting. Use this address with them:

```
https://mcp.entia.systems/mcp/connect
```

It is the same server, with the same 9 tools and prices as `https://mcp.entia.systems/mcp`. The only difference is that it
asks for access on the first request, so the client opens the ENTIA page where you sign in or get a key. Every other client
should keep using `https://mcp.entia.systems/mcp`.

## opencode

`opencode.json` (opencode 1.x):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "entia": {
      "type": "remote",
      "url": "https://mcp.entia.systems/mcp/connect"
    }
  }
}
```

Then run `opencode mcp auth entia`. To sign in again with another key, run `opencode mcp logout entia` first.

## Cline

`~/.cline/data/settings/cline_mcp_settings.json` for the CLI, or MCP Servers → Configure in the editor extension:

```json
{
  "mcpServers": {
    "entia": {
      "type": "streamableHttp",
      "url": "https://mcp.entia.systems/mcp/connect"
    }
  }
}
```

In the CLI, run `cline mcp` and choose "Authorize OAuth".

## GitHub Copilot CLI

```bash
copilot mcp add --transport http entia https://mcp.entia.systems/mcp/connect
```

Inside Copilot CLI, run `/mcp auth entia`.

## Gemini CLI

```bash
gemini mcp add --transport http entia https://mcp.entia.systems/mcp/connect
```

Inside Gemini CLI, run `/mcp auth entia`. The server is added to the current project; add `--scope user` for all projects.

## Qwen Code

```bash
qwen mcp add --transport http entia https://mcp.entia.systems/mcp/connect
```

Inside Qwen Code, open `/mcp`, select `entia` and choose Authenticate.

## Without a browser

Use `https://mcp.entia.systems/mcp` and send your key in the `X-ENTIA-Key` header. Get a key at
https://entia.systems/mcp-setup. Never commit it.
