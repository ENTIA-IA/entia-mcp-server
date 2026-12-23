# ENTIA in Claude Code

## With an API key

```bash
export ENTIA_API_KEY=entia_live_...
claude mcp add --transport http entia https://mcp.entia.systems/mcp --header "X-ENTIA-Key: $ENTIA_API_KEY"
```

To share it with your team, commit [`.mcp.json`](mcp.json) at the project root (as `.mcp.json`). Claude Code
expands `${ENTIA_API_KEY}` from each developer's environment, so no key goes into git.

## With OAuth (no key in the shell)

```bash
claude mcp add --transport http entia https://mcp.entia.systems/mcp
```

Then run `/mcp` in Claude Code and choose *Authenticate*.

## Claude (claude.ai and Claude Desktop)

Settings, Connectors, *Add custom connector*, URL `https://mcp.entia.systems/mcp`. Sign in with OAuth.

## Try it

- `/mcp` lists the 8 ENTIA tools.
- *"Use ENTIA coverage_and_prices and tell me which identifier each country needs."* (free)
- *"Check our top 5 suppliers in suppliers.csv with ENTIA verify_company and screen_sanctions, and write the result with receipt ids to suppliers_checked.csv."* (EUR 0.30 per supplier at most)
