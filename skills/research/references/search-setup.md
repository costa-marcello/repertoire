# Search Setup

<!-- Connecting Keenable and Parallel Search, and what to do when one fails. For the user, not the agents -->

## Contents

1. [What each one adds](#what-each-one-adds)
2. [Connect Keenable](#connect-keenable)
3. [Connect Parallel Search](#connect-parallel-search)
4. [Troubleshooting](#troubleshooting)

## What each one adds

The skill works without either, through Claude's built-in WebSearch and WebFetch, but those cannot read Reddit or X.

| | Keenable | Parallel Search | Built-in |
|---|---|---|---|
| Used as | Main search | Second opinion, or main when Keenable is missing | Last resort |
| Date filter | Yes | No | No |
| Reddit, X | Yes | Yes | No |
| LinkedIn | Yes | No | No |
| Cost | Free without an account, at lower limits. A free account gives 100,000 requests a month | Free without an account, at lower limits. A signed-in account is billed at Parallel's API prices after any free usage | Part of Claude |

Both run on their providers' servers, so they work in Claude Code, Cowork and cloud sessions. Limits and prices change: see https://docs.keenable.ai/rate-limits, https://docs.keenable.ai/credits and https://docs.parallel.ai/getting-started/pricing.

Keep API keys in your own user settings, never in a repository.

## Connect Keenable

- **Claude and Cowork:** Customize > Connectors > Add custom connector, name it `Keenable`, enter `https://api.keenable.ai/mcp-oauth`, connect, and sign in. On Team and Enterprise plans an owner adds it first.
- **Claude Code:**

```bash
claude mcp add --scope user --transport http keenable https://api.keenable.ai/mcp
```

That runs without an account. To use an account's allowance, add `--header "X-API-Key: <your key>"`.

## Connect Parallel Search

- **Claude and Cowork:** Customize > Connectors > Add custom connector, name it `Parallel`, and enter `https://mcp.parallel.ai/mcp`. No sign-in is needed. `https://mcp.parallel.ai/mcp?login` signs in to a Parallel account, which can be billed.
- **Claude Code:**

```bash
claude mcp add --scope user --transport http parallel https://mcp.parallel.ai/mcp
```

The older address, `https://search.parallel.ai/mcp`, still works for existing connections, with the same two search tools.

## Troubleshooting

In Claude Code, `claude mcp list` shows whether each server is connected, and `/mcp` signs in again. In Claude and Cowork, check that the connector is on in the chat.

| What the footer says | What to do |
|----------------------|------------|
| Keenable or Parallel not connected | Add it as above. A claude.ai connector reaches Claude Code only when Claude Code is signed in with that claude.ai account |
| Rate limited | Sign in or add a key for higher limits, or connect the other one as well |
| Out of credits (HTTP 402) | Wait for the allowance to renew, or connect without the account |
| Signed out (HTTP 401) | Reconnect it. `https://api.keenable.ai/mcp-oauth` always needs a sign-in |
