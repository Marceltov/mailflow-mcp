# How it works

mailflow-mcp is one Python module with hand-written tools: MailFlow has no OpenAPI spec to generate them from. The sign-in and the HTTP app come from a library, [Sesamcp](https://sesamcp.marceltov.de/).

```mermaid
flowchart TD
  C[MCP client] -->|call with login token| A
  subgraph P["mailflow-mcp"]
    A[Sign-in] -->|arguments| T[17 tools]
    T -->|route| G[GuardedTransport:<br/>only ALLOWED_CALLS]
  end
  G -->|API call with mfat_ token| B[MailFlow backend]
```

From top to bottom: the sign-in decides who gets in, the tools shape the call, and the transport refuses every route that isn't on the list.

## A tool call

```mermaid
sequenceDiagram
  participant C as Client
  participant M as mailflow-mcp
  participant B as MailFlow
  C->>M: tool call with the login token
  M->>B: API call with the mfat_ token
  B-->>M: data, or 401 / 403
  M-->>C: result
```

mailflow-mcp swaps the tokens, MailFlow judges the `mfat_…` token on every call. How the login token comes about is in [Connect a client](connecting.md#what-happens-at-the-sign-in).

## What it stores

The logins: each login token with the `mfat_…` token behind it, encrypted, in `/data/oauth`. No mail ([Security](security.md)).

## Keeping up with MailFlow

MailFlow's token API changes with its releases. A daily CI job compares MailFlow's allowlist with a recorded copy, and `dev/live-smoke.py` calls the read tools against a real instance ([Development](development.md)).
