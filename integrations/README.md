# Connect ENTIA to your tools

| Client | Folder | Auth |
|---|---|---|
| Claude (claude.ai, Desktop) and Claude Code | [`claude-code/`](claude-code/) | OAuth 2.1 or `X-ENTIA-Key` |
| ChatGPT (developer mode) | [`chatgpt/`](chatgpt/) | OAuth 2.1 |
| Cursor | [`cursor/`](cursor/) | `X-ENTIA-Key` or OAuth (one-click link) |
| Windsurf | [`windsurf/`](windsurf/) | `X-ENTIA-Key` |
| VS Code (Copilot agent mode) | [`vscode/`](vscode/) | `X-ENTIA-Key` (prompted, stored securely) |
| Codex | [`codex/`](codex/) | `X-ENTIA-Key` or OAuth |
| opencode, Cline, GitHub Copilot CLI, Gemini CLI, Qwen Code | [`sign-in-on-connect/`](sign-in-on-connect/) | OAuth 2.1, at `/mcp/connect` |
| n8n | [`n8n/`](n8n/) | Header Auth credential |

Server: `https://mcp.entia.systems/mcp` (Streamable HTTP). Keys: https://entia.systems/mcp-setup.
`coverage_and_prices` is free and needs no key. Never commit a key: every config here reads it from the environment
or from the client's secret store.
